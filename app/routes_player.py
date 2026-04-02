import os
import random
import uuid
from PIL import Image
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, abort, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename

from app.extensions import db, socketio, limiter
from app.models import Character, GameSession

def get_current_session_state():
    session_record = GameSession.query.first()
    if session_record:
        return session_record.state
    return 'waiting'

def save_portrait(file, crop_data=None):
    """Renames file to unique UUID, crops if data provided, and saves to UPLOAD_FOLDER."""
    if not file or file.filename == '':
        return None
    
    # Extract extension
    _, ext = os.path.splitext(file.filename)
    # Generate unique filename
    filename = f"{uuid.uuid4().hex}{ext.lower()}"
    
    # Use the dynamic static/uploads folder
    upload_dir = os.path.join(current_app.static_folder, 'uploads')
    os.makedirs(upload_dir, exist_ok=True)
    
    save_path = os.path.join(upload_dir, filename)
    
    # Ensure any temporary file is closed before we process it
    file.seek(0)
    
    if crop_data:
        try:
            img = Image.open(file)
            # crop_data is (x, y, w, h)
            x, y, w, h = crop_data
            # PIL crop is (left, top, right, bottom)
            img = img.crop((x, y, x + w, y + h))
            # Ensure it's RGB if saving as JPEG, but PNG is better for transparency
            if ext.lower() in ['.jpg', '.jpeg']:
                img = img.convert('RGB')
            img.save(save_path)
        except Exception as e:
            print(f"Error cropping image: {e}")
            file.seek(0)
            file.save(save_path)
    else:
        file.save(save_path)
        
    return f"uploads/{filename}"

player_bp = Blueprint('player', __name__)

UPLOAD_FOLDER = os.path.join('static', 'uploads')

@player_bp.route('/characters')
@login_required
def characters():
    # Clear session character if we are back at selection
    user_characters = current_user.characters
    return render_template('characters.html', characters=user_characters)

@player_bp.route('/create_character', methods=['GET', 'POST'])
@login_required
@limiter.limit("10/minute")
def create_character():
    # Players can create up to 3 characters. GMs have no limit.
    if current_user.role != 'gm' and len(current_user.characters) >= 3:
        current_app.logger.warning(f"SECURITY: User {current_user.username} (ID: {current_user.id}) attempted to create character beyond limit (3).")
        flash("You have reached the maximum number of characters (3).", "error")
        return redirect(url_for('player.characters'))

    if request.method == 'POST':
        name = request.form.get('name')
        max_hp = request.form.get('max_hp')
        
        if not name or not max_hp:
            flash("Name and Max HP are required.", "error")
            return redirect(url_for('player.create_character'))
            
        # Uniqueness check
        if Character.query.filter_by(name=name).first():
            flash(f"A character named '{name}' already exists. Please pick a unique name.", "error")
            return redirect(url_for('player.create_character'))

        try:
            max_hp = int(max_hp)
        except ValueError:
            flash("Max HP must be a number.", "error")
            return redirect(url_for('player.create_character'))
            
        current_hp = max_hp
        portrait = request.files.get('portrait')
        has_frame = 'has_frame' in request.form
        
        # Crop data
        try:
            crop_x = float(request.form.get('crop_x', 0))
            crop_y = float(request.form.get('crop_y', 0))
            crop_w = float(request.form.get('crop_w', 0))
            crop_h = float(request.form.get('crop_h', 0))
            crop_data = (crop_x, crop_y, crop_w, crop_h) if crop_w > 0 and crop_h > 0 else None
        except (ValueError, TypeError):
            crop_data = None

        web_path = save_portrait(portrait, crop_data=crop_data)

        character = Character(
            name=name, 
            max_hp=max_hp, 
            image_path=web_path, 
            has_frame=has_frame,
            crop_x=crop_x if crop_data else 0.0,
            crop_y=crop_y if crop_data else 0.0,
            crop_w=crop_w if crop_data else 100.0,
            crop_h=crop_h if crop_data else 100.0,
            user_id=current_user.id, 
            current_hp=current_hp)
        db.session.add(character)
        db.session.commit()
        current_app.logger.info(f"User {current_user.username} (ID: {current_user.id}) created character {name} (ID: {character.id}).")
        return redirect(url_for('player.characters'))
    return render_template('create_character.html')

@player_bp.route('/character/<int:character_id>/edit', methods=['GET', 'POST'])
@login_required
@limiter.limit("10/minute")
def edit_character(character_id):
    character = Character.query.get_or_404(character_id)
    if not character or character.user_id != current_user.id:
        current_app.logger.warning(f"SECURITY: User {current_user.username} (ID: {current_user.id}) unauthorized attempt to edit character ID {character_id}.")
        abort(403)
    
    session_state = get_current_session_state()
    if session_state == 'battle':
        flash("You cannot edit your character during a battle.", "error")
        return redirect(url_for('player.characters'))
    
    if request.method == 'POST':
        new_name = request.form.get('name')
        new_max_hp = request.form.get('max_hp')
        new_current_hp = request.form.get('current_hp')
        
        if not new_name or not new_max_hp or not new_current_hp:
            flash("Name, Max HP, and Current HP are required.", "error")
            return redirect(url_for('player.edit_character', character_id=character_id))
        
        # Uniqueness check (excluding self)
        if Character.query.filter(Character.name == new_name, Character.id != character_id).first():
            flash(f"A character named '{new_name}' already exists. Please pick a unique name.", "error")
            return redirect(url_for('player.edit_character', character_id=character_id))

        try:
            character.max_hp = int(new_max_hp)
            character.current_hp = int(new_current_hp)
        except ValueError:
            flash("HP values must be numbers.", "error")
            return redirect(url_for('player.edit_character', character_id=character_id))

        # Portrait processing
        portrait = request.files.get('portrait')
        character.has_frame = 'has_frame' in request.form
        
        # Update crop data
        try:
            crop_x = float(request.form.get('crop_x', character.crop_x))
            crop_y = float(request.form.get('crop_y', character.crop_y))
            crop_w = float(request.form.get('crop_w', character.crop_w))
            crop_h = float(request.form.get('crop_h', character.crop_h))
            crop_data = (crop_x, crop_y, crop_w, crop_h) if crop_w > 0 and crop_h > 0 else None
        except (ValueError, TypeError):
            crop_data = None
        
        if portrait and portrait.filename != '':
            # Use the dynamic static folder
            static_dir = current_app.static_folder
            
            # Optional: Delete old file if it exists to save space
            if character.image_path:
                old_path = os.path.join(static_dir, character.image_path)
                if os.path.exists(old_path):
                    try:
                        os.remove(old_path)
                    except Exception:
                        pass # Ignore deletion errors
            
            character.image_path = save_portrait(portrait, crop_data=crop_data)
            # Only update crop fields if a new image was uploaded and cropped
            if crop_data:
                character.crop_x = crop_x
                character.crop_y = crop_y
                character.crop_w = crop_w
                character.crop_h = crop_h
        elif crop_data:
            # Re-crop existing image if crop data changed but no new file uploaded
            if character.image_path:
                static_dir = current_app.static_folder
                old_path = os.path.join(static_dir, character.image_path)
                if os.path.exists(old_path):
                    try:
                        # Re-process existing image with new crop data
                        img = Image.open(old_path)
                        
                        # Extract extension for saving
                        _, ext = os.path.splitext(character.image_path)
                        
                        # crop_data is (x, y, w, h)
                        x, y, w, h = crop_data
                        img = img.crop((x, y, x + w, y + h))
                        
                        if ext.lower() in ['.jpg', '.jpeg']:
                            img = img.convert('RGB')
                        
                        img.save(old_path)
                        current_app.logger.info(f"Re-cropped existing portrait for character {character.name} (ID: {character_id}) at {old_path}")
                    except Exception as e:
                        current_app.logger.error(f"Error re-cropping existing portrait: {e}")
                
                character.crop_x = crop_x
                character.crop_y = crop_y
                character.crop_w = crop_w
                character.crop_h = crop_h

        character.name = new_name
        db.session.commit()
        flash(f"Character '{character.name}' updated successfully.", "success")
        return redirect(url_for('player.characters'))
    return render_template('edit_character.html', character=character)


@player_bp.route('/select_character/<int:character_id>', methods=['POST'])
@login_required
@limiter.limit("10/minute")
def select_character(character_id):
    character = Character.query.get(character_id)
    if character and character.user_id == current_user.id:
        # Check 4-player limit
        from app.events.connection import connected_players
        active_char_ids = set(connected_players.values())
        user_has_active_char = False
        for cid in active_char_ids:
            c = Character.query.get(cid)
            if c and c.user_id == current_user.id:
                user_has_active_char = True
                break
        
        if len(active_char_ids) >= 4 and not user_has_active_char:
            session['selected_character'] = character_id # Store it even for spectators!
            # Clear existing flashes to avoid contradictory messages
            session.pop('_flashes', None)
            flash("The battle is full (maximum 4 players). You have joined as a spectator.", "warning")
            current_app.logger.info(f"User {current_user.username} (ID: {current_user.id}) joined as spectator (Limit reached) with character {character.name} (ID: {character_id}).")
            return redirect(url_for('player.spectator'))

        session['selected_character'] = character_id
        # Clear existing flashes to avoid contradictory messages
        session.pop('_flashes', None)
        current_app.logger.info(f"User {current_user.username} (ID: {current_user.id}) selected character {character.name} (ID: {character_id}) and entering lobby.")
        return redirect(url_for('player.lobby'))
    else:
        current_app.logger.warning(f"SECURITY: User {current_user.username} (ID: {current_user.id}) failed to select character ID {character_id}: Not found or access denied.")
        flash("Character not found or access denied.", "error")
        return redirect(url_for('player.characters'))

@player_bp.route('/character/<int:character_id>/delete', methods=['POST'])
@login_required
@limiter.limit("10/minute")
def delete_character(character_id):
    character = Character.query.get_or_404(character_id)
    if character.user_id != current_user.id:
        current_app.logger.warning(f"SECURITY: User {current_user.username} (ID: {current_user.id}) unauthorized attempt to delete character {character.name} (ID: {character_id}).")
        abort(403)
    
    session_state = get_current_session_state()
    if session_state == 'battle':
        current_app.logger.warning(f"User {current_user.username} (ID: {current_user.id}) attempt to delete character {character.name} (ID: {character_id}) during battle.")
        flash("You cannot delete your character during a battle.", "error")
        return redirect(url_for('player.characters'))
    
    # Check if this character is currently selected in any active session
    from app.events.connection import connected_players
    if character.id in connected_players.values():
        current_app.logger.warning(f"User {current_user.username} (ID: {current_user.id}) attempt to delete character {character.name} (ID: {character_id}) while connected to battle.")
        flash("You cannot delete a character that is currently in a battle.", "error")
        return redirect(url_for('player.characters'))

    # Delete portrait file if it exists
    if character.image_path:
        static_dir = current_app.static_folder
        file_path = os.path.join(static_dir, character.image_path)
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
                current_app.logger.info(f"Deleted portrait for character {character.name} (ID: {character_id}): {file_path}")
            except Exception as e:
                current_app.logger.error(f"Error deleting character portrait for {character.name} (ID: {character_id}): {e}")

    # If this character was selected in the current session, clear it
    if session.get('selected_character') == character_id:
        session.pop('selected_character', None)

    char_name = character.name
    db.session.delete(character)
    db.session.commit()
    current_app.logger.info(f"User {current_user.username} (ID: {current_user.id}) deleted character {char_name} (ID: {character_id}).")
    flash(f"Character '{char_name}' deleted.", "success")
    return redirect(url_for('player.characters'))

@player_bp.route('/spectator')
@login_required
def spectator():
    # Clear character selection ONLY if they are NOT forced to spectate.
    # We use a 'direct' flag for explicit spectator joins.
    if request.args.get('direct'):
        if 'selected_character' in session:
            char_id = session.pop('selected_character')
            current_app.logger.info(f"User {current_user.username} (ID: {current_user.id}) cleared character selection (ID: {char_id}) to join as spectator directly.")
    
    game_session = GameSession.query.first()
    # Log to app.logger so it shows up in log files too
    current_app.logger.info(f"User {current_user.username} (ID: {current_user.id}) entering spectator view. Session: {game_session.state if game_session else 'None'}")
    from app.models import PlacedCreature
    from app.events.connection import get_active_characters
    placed_creatures = PlacedCreature.query.filter_by(game_session_id=game_session.id).all() if game_session else []
    active_characters = get_active_characters()
    
    return render_template('spectator.html', 
                           game_session=game_session,
                           placed_creatures=placed_creatures,
                           active_characters=active_characters)

@player_bp.route('/lobby')
@login_required
def lobby():
    char_id = session.get('selected_character')
    if not char_id:
        current_app.logger.warning(f"User {current_user.username} (ID: {current_user.id}) attempted to access lobby without selected character.")
        return redirect(url_for('player.characters'))
        
    character = Character.query.get(char_id)
    if not character:
        current_app.logger.warning(f"User {current_user.username} (ID: {current_user.id}) selected character ID {char_id} not found when accessing lobby.")
        return redirect(url_for('player.characters'))

    game_session = GameSession.query.first()
    if game_session and game_session.state == 'battle':
        current_app.logger.info(f"User {current_user.username} (ID: {current_user.id}) redirecting from lobby to active battle.")
        return redirect(url_for('player.battle'))

    return render_template('lobby.html', character=character)

@player_bp.route('/exit_battle', methods=['GET', 'POST'])
@login_required
def exit_battle():
    char_id = session.get('selected_character')
    if 'selected_character' in session:
        session.pop('selected_character')
    
    current_app.logger.info(f"User {current_user.username} (ID: {current_user.id}) exiting battle. Character ID: {char_id}")
    
    if request.args.get('kicked'):
        flash("You have been removed from the battle by the GM.", "warning")
    return redirect(url_for('player.characters'))

@player_bp.route('/join_battle', methods=['POST'])
@login_required
def join_battle():
    # If they joined spectators right away (no character in session),
    # redirect to character select screen with a flash message.
    char_id = session.get('selected_character')
    if not char_id:
        current_app.logger.info(f"User {current_user.username} (ID: {current_user.id}) joining battle from spectator without selected character. Redirecting to character selection.")
        flash("Please select a character to join the battle.", "info")
        return redirect(url_for('player.characters'))

    # 1. Check if slots are available (limit 4 for testing)
    from app.events.connection import connected_players
    active_char_ids = set(connected_players.values())
    
    # 2. Check if user already has an active character
    user_has_active_char = False
    for cid in active_char_ids:
        c = Character.query.get(cid)
        if c and c.user_id == current_user.id:
            user_has_active_char = True
            break
            
    if len(active_char_ids) >= 4 and not user_has_active_char:
        current_app.logger.info(f"User {current_user.username} (ID: {current_user.id}) attempt to join battle failed: Limit reached.")
        session.pop('_flashes', None)
        flash("The battle is full. You cannot join yet.", "error")
        return redirect(url_for('player.spectator'))
        
    # 3. If they have characters, let them pick one (or just pick the first one for simplicity if they only have one)
    user_characters = current_user.characters
    if not user_characters:
        current_app.logger.warning(f"User {current_user.username} (ID: {current_user.id}) attempt to join battle failed: No characters.")
        session.pop('_flashes', None)
        flash("You need to create a character first.", "error")
        return redirect(url_for('player.create_character'))
        
    # If they already have a character selected in their session, just use that!
    char_id = session.get('selected_character')
    if char_id:
        character = Character.query.get(char_id)
        if character and character.user_id == current_user.id:
            current_app.logger.info(f"User {current_user.username} (ID: {current_user.id}) joining battle with selected character {character.name} (ID: {char_id}).")
            session.pop('_flashes', None)
            
            # If they had a character selected and were forced to spectate,
            # they should be redirected to battle with selected character immediately.
            game_session = GameSession.query.first()
            if game_session and game_session.state == 'battle':
                flash("Re-joining battle with your selected character.", "success")
                return redirect(url_for('player.battle'))
            
            flash("Re-joining battle with your selected character.", "success")
            return redirect(url_for('player.lobby'))

    # Otherwise, redirect to character select
    current_app.logger.info(f"User {current_user.username} (ID: {current_user.id}) redirecting to character select to join battle.")
    session.pop('_flashes', None)
    flash("Slot available! Please select a character to join.", "success")
    return redirect(url_for('player.characters'))

@player_bp.route('/battle')
@login_required
def battle():
    char_id = session.get('selected_character')
    if not char_id:
        current_app.logger.warning(f"User {current_user.username} (ID: {current_user.id}) attempted to access battle without selected character.")
        return redirect(url_for('player.characters'))
        
    character = Character.query.get(char_id)
    if not character:
        current_app.logger.warning(f"User {current_user.username} (ID: {current_user.id}) selected character ID {char_id} not found when accessing battle.")
        return redirect(url_for('player.characters'))

    game_session = GameSession.query.first()
    if not game_session or game_session.state == 'waiting':
        current_app.logger.info(f"User {current_user.username} (ID: {current_user.id}) redirecting from battle to lobby (Session not in battle state).")
        return redirect(url_for('player.lobby'))

    from app.models import PlacedCreature
    from app.events.connection import get_active_characters
    placed_creatures = PlacedCreature.query.filter_by(game_session_id=game_session.id).all()
    active_characters = get_active_characters(include_char_id=char_id)

    current_app.logger.info(f"User {current_user.username} (ID: {current_user.id}) entering battle view with character {character.name} (ID: {char_id}).")
    return render_template('battle.html', character=character, game_session=game_session, placed_creatures=placed_creatures, active_characters=active_characters)
