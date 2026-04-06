import os
import random
import uuid
from PIL import Image
from flask import Blueprint, render_template, request, redirect, url_for, abort, jsonify, flash, current_app
from flask_login import login_required, current_user
from flask_socketio import emit
from werkzeug.utils import secure_filename

from app.extensions import db, socketio, limiter
from app.models import User, Creature, Background, GameSession, PlacedCreature, Character

gm_bp = Blueprint('gm', __name__)

UPLOAD_FOLDER = os.path.join('static', 'uploads')

def save_portrait(file, crop_data=None):
    """Renames file to unique UUID, crops if data provided, and saves to UPLOAD_FOLDER."""
    if not file or file.filename == '':
        return None
    
    # Extract extension
    _, ext = os.path.splitext(file.filename)
    # Generate unique filename
    filename = f"{uuid.uuid4().hex}{ext.lower()}"
    
    # Ensure directory exists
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
            # Ensure it's RGB if saving as JPEG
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

@gm_bp.route('/dashboard', methods=['GET', 'POST'])
@login_required
def dashboard():
    if current_user.role != 'gm':
        abort(403)
    pending_users = User.query.filter_by(role='player', approved=False).all()
    creatures = Creature.query.all()
    backgrounds = Background.query.all()
    # Find the active session, whether it's waiting or in battle
    active_session = GameSession.query.first()
    if active_session:
        placed_creatures = PlacedCreature.query.filter_by(game_session_id=active_session.id).all()
    else:
        placed_creatures = []
        
    from app.events.connection import get_active_characters
    active_characters = get_active_characters()
    
    return render_template(
        'dashboard.html',
        pending_users=pending_users,
        creatures=creatures,
        backgrounds=backgrounds,
        active_session=active_session,
        placed_creatures=placed_creatures,
        active_characters=active_characters)

@gm_bp.route('/place_creature/<int:creature_id>', methods=['POST'])
@login_required
@limiter.limit("30/minute")
def place_creature(creature_id):
    if current_user.role != 'gm':
        current_app.logger.warning(f"SECURITY: User {current_user.username} (ID: {current_user.id}) unauthorized attempt to place creature.")
        abort(403)
    current_session = GameSession.query.first()
    if not current_session:
        current_app.logger.warning(f"GM {current_user.username} attempt to place creature without active session.")
        abort(404)
        
    if current_session.state == 'waiting':
        # Enforce 13-creature limit
        creature_count = PlacedCreature.query.filter_by(game_session_id=current_session.id).count()
        if creature_count >= 13:
            current_app.logger.warning(f"GM {current_user.username} reached maximum creature limit (13).")
            return jsonify({"status": "error", "message": "Maximum creature limit (13) reached for this battle."}), 400

    template = Creature.query.get(creature_id)
    if not template:
        current_app.logger.warning(f"GM {current_user.username} attempt to place non-existent creature ID {creature_id}.")
        return jsonify({"status": "error", "message": "Creature template not found"}), 404
    # coordinates and dimensions are percentages of the 16:9 board.
    placed_creature = PlacedCreature(
        game_session_id=current_session.id,
        creature_id=template.id,
        x_pos=50.0,
        y_pos=50.0,
        width=10.0,
        height=15.0,
        z_index=1,
        current_hp=template.current_hp if template.current_hp is not None else template.max_hp,
        max_hp=template.max_hp
    )
    db.session.add(placed_creature)
    db.session.commit()
    
    # Broadcast the new token to all players
    socketio.emit('token_added', {
        'token_id': placed_creature.id,
        'creature_id': template.id,
        'name': template.name,
        'image_path': template.image_path,
        'has_frame': template.has_frame,
        'current_hp': placed_creature.current_hp, # Use instance HP
        'max_hp': placed_creature.max_hp,         # Use instance HP
        'x_pos': placed_creature.x_pos,
        'y_pos': placed_creature.y_pos,
        'width': placed_creature.width,
        'height': placed_creature.height,
        'z_index': placed_creature.z_index,
        'hp_visible': placed_creature.hp_visible,
        'name_visible': placed_creature.name_visible
    }, room='battle_room')

    current_app.logger.info(f"GM {current_user.username} placed creature {template.name} (ID: {template.id}) on board (Placed ID: {placed_creature.id})")
    return jsonify({"status": "success", "token_id": placed_creature.id})

@gm_bp.route('/update_token/<int:token_id>', methods=['POST'])
@login_required
def update_token(token_id):
    if current_user.role != 'gm':
        current_app.logger.warning(f"SECURITY: User {current_user.username} (ID: {current_user.id}) unauthorized attempt to update token.")
        abort(403)
    token = PlacedCreature.query.get(token_id)
    if not token:
        current_app.logger.warning(f"GM {current_user.username} attempt to update non-existent token ID {token_id}.")
        abort(404)
        
    data = request.get_json()
    token.x_pos = data.get('x_pos', token.x_pos)
    token.y_pos = data.get('y_pos', token.y_pos)
    token.width = data.get('width', token.width)
    token.height = data.get('height', token.height)
    token.z_index = data.get('z_index', token.z_index)
    db.session.commit()
    
    # Sync token across clients
    socketio.emit('token_updated', {
        'token_id': token.id,
        'x_pos': token.x_pos,
        'y_pos': token.y_pos,
        'width': token.width,
        'height': token.height,
        'z_index': token.z_index
    }, room='battle_room')
    
    current_app.logger.info(f"GM {current_user.username} updated token ID {token_id} position/size: x={token.x_pos}, y={token.y_pos}, w={token.width}, h={token.height}")
    return {"status": "success"}

@gm_bp.route('/bring_forward/<int:token_id>', methods=['POST'])
@login_required
def bring_forward(token_id):
    if current_user.role != 'gm':
        current_app.logger.warning(f"SECURITY: User {current_user.username} (ID: {current_user.id}) unauthorized attempt to bring token forward.")
        abort(403)
    token = PlacedCreature.query.get(token_id)
    if not token:
        current_app.logger.warning(f"GM {current_user.username} attempt to bring forward non-existent token ID {token_id}.")
        abort(404)
    max_z_index = db.session.query(db.func.max(PlacedCreature.z_index)).filter_by(game_session_id=token.game_session_id).scalar()
    token.z_index = (max_z_index or 0) + 1
    db.session.commit()
    
    # Sync token across clients
    socketio.emit('token_updated', {
        'token_id': token.id,
        'x_pos': token.x_pos,
        'y_pos': token.y_pos,
        'width': token.width,
        'height': token.height,
        'z_index': token.z_index
    }, room='battle_room')
    
    current_app.logger.info(f"GM {current_user.username} brought token ID {token_id} forward. New z-index: {token.z_index}")
    return {"status": "success", "new_z_index": token.z_index}

@gm_bp.route('/remove_token/<int:token_id>', methods=['POST'])
@login_required
def remove_token(token_id):
    if current_user.role != 'gm':
        current_app.logger.warning(f"SECURITY: User {current_user.username} (ID: {current_user.id}) unauthorized attempt to remove token.")
        abort(403)
    token = PlacedCreature.query.get(token_id)
    if not token:
        current_app.logger.warning(f"GM {current_user.username} attempt to remove non-existent token ID {token_id}.")
        abort(404)
        
    creature_name = token.creature.name
    db.session.delete(token)
    db.session.commit()
    
    # Always broadcast the removal, even if curtain is dropped, 
    # so the GM's own view (which is a client) can remove it.
    socketio.emit('token_removed', {'token_id': token_id}, room='battle_room')
    
    current_app.logger.info(f"GM {current_user.username} removed creature {creature_name} (Token ID: {token_id}) from board.")
    return {"status": "success"}

@gm_bp.route('/toggle_hp/<int:token_id>', methods=['POST'])
@login_required
def toggle_hp(token_id):
    if current_user.role != 'gm':
        current_app.logger.warning(f"SECURITY: User {current_user.username} (ID: {current_user.id}) unauthorized attempt to toggle HP visibility.")
        abort(403)
    token = PlacedCreature.query.get(token_id)
    if not token:
        current_app.logger.warning(f"GM {current_user.username} attempt to toggle HP visibility for non-existent token ID {token_id}.")
        abort(404)
    token.hp_visible = not token.hp_visible
    db.session.commit()
    
    # Sync visibility toggles
    socketio.emit('hp_visibility_toggled', {
        'token_id': token.id,
        'hp_visible': token.hp_visible,
        'current_hp': token.current_hp, # Use instance HP
        'max_hp': token.max_hp          # Use instance HP
    }, room='battle_room')
        
    current_app.logger.info(f"GM {current_user.username} toggled HP visibility for token ID {token_id}. Visible: {token.hp_visible}")
    return {"status": "success", "hp_visible": token.hp_visible}

@gm_bp.route('/toggle_name/<int:token_id>', methods=['POST'])
@login_required
def toggle_name(token_id):
    if current_user.role != 'gm':
        current_app.logger.warning(f"SECURITY: User {current_user.username} (ID: {current_user.id}) unauthorized attempt to toggle name visibility.")
        abort(403)
    token = PlacedCreature.query.get(token_id)
    if not token:
        current_app.logger.warning(f"GM {current_user.username} attempt to toggle name visibility for non-existent token ID {token_id}.")
        abort(404)
    token.name_visible = not token.name_visible
    db.session.commit()
    
    # Sync visibility toggles
    socketio.emit('name_visibility_toggled', {
        'token_id': token.id,
        'name_visible': token.name_visible,
        'name': token.creature.name
    }, room='battle_room')
        
    current_app.logger.info(f"GM {current_user.username} toggled name visibility for token ID {token_id}. Visible: {token.name_visible}")
    return {"status": "success", "name_visible": token.name_visible}

@gm_bp.route('/create_creature', methods=['GET', 'POST'])
@login_required
def create_creature():
    if current_user.role != 'gm':
        current_app.logger.warning(f"SECURITY: User {current_user.username} (ID: {current_user.id}) unauthorized attempt to create creature.")
        abort(403)
    
    if request.method == 'POST':
        name = request.form.get('name')
        max_hp = request.form.get('max_hp')
        if not name or not max_hp:
            flash("Name and Max HP are required.", "error")
            return redirect(url_for('gm.dashboard'))
        try:
            max_hp = int(max_hp)
        except ValueError:
            flash("Max HP must be a number.", "error")
            return redirect(url_for('gm.dashboard'))
        
        current_hp = max_hp
        has_frame = 'has_frame' in request.form
        portrait = request.files.get('portrait')
        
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

        creature = Creature(
            name=name,
            max_hp=max_hp,
            image_path=web_path,
            has_frame=has_frame,
            current_hp=current_hp,
            crop_x=crop_x if crop_data else 0.0,
            crop_y=crop_y if crop_data else 0.0,
            crop_w=crop_w if crop_data else 100.0,
            crop_h=crop_h if crop_data else 100.0
        )
        db.session.add(creature)
        db.session.commit()
        return redirect(url_for('gm.dashboard'))
    return redirect(url_for('gm.dashboard'))

@gm_bp.route('/creature/<int:creature_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_creature(creature_id):
    if current_user.role != 'gm':
        current_app.logger.warning(f"SECURITY: User {current_user.username} (ID: {current_user.id}) unauthorized attempt to edit creature.")
        abort(403)
    creature = Creature.query.get_or_404(creature_id)
    if request.method == 'POST' and creature:
        new_name = request.form.get('name')
        new_max_hp = request.form.get('max_hp')
        new_current_hp = request.form.get('current_hp')
        if not new_name or not new_max_hp or not new_current_hp:
            flash("Name, Max HP, and Current HP are required.", "error")
            return redirect(url_for('gm.edit_creature', creature_id=creature_id))
        
        # Portrait processing
        portrait = request.files.get('portrait')
        creature.has_frame = 'has_frame' in request.form
        
        # Update crop data
        try:
            crop_x = float(request.form.get('crop_x', creature.crop_x))
            crop_y = float(request.form.get('crop_y', creature.crop_y))
            crop_w = float(request.form.get('crop_w', creature.crop_w))
            crop_h = float(request.form.get('crop_h', creature.crop_h))
            crop_data = (crop_x, crop_y, crop_w, crop_h) if crop_w > 0 and crop_h > 0 else None
        except (ValueError, TypeError):
            crop_data = None
            
        if portrait and portrait.filename != '':
            # Enforce single image storage
            if creature.image_path:
                old_path = os.path.join('app', 'static', creature.image_path)
                if os.path.exists(old_path):
                    try:
                        os.remove(old_path)
                    except Exception:
                        pass
            
            creature.image_path = save_portrait(portrait, crop_data=crop_data)
            if crop_data:
                creature.crop_x = crop_x
                creature.crop_y = crop_y
                creature.crop_w = crop_w
                creature.crop_h = crop_h

        # Update the template
        creature.name = new_name
        creature.max_hp = int(new_max_hp)
        creature.current_hp = int(new_current_hp)
        db.session.commit()
        
        # Broadcast the update
        socketio.emit('template_updated', {
            'id': creature.id,
            'name': creature.name,
            'max_hp': creature.max_hp,
            'current_hp': creature.current_hp,
            'has_frame': creature.has_frame,
            'image_path': creature.image_path
        }, room='battle_room')
        
        return redirect(url_for('gm.dashboard'))
    return render_template('edit_creature.html', creature=creature)

@gm_bp.route('/create_background', methods=['GET', 'POST'])
@login_required
def create_background():
    if current_user.role != 'gm':
        current_app.logger.warning(f"SECURITY: User {current_user.username} (ID: {current_user.id}) unauthorized attempt to create background.")
        abort(403)
    else:
        if request.method == 'POST':
            name = request.form.get('name')
            if not name:
                flash("Background name is required.", "error")
                return redirect(url_for('gm.dashboard'))
            image = request.files.get('image')
            if image and image.filename != '':
                filename = secure_filename(image.filename)
                # Ensure filename is unique to avoid collisions
                filename = f"{uuid.uuid4().hex}_{filename}"
                save_path = os.path.join(current_app.static_folder, 'uploads', filename)
                os.makedirs(os.path.dirname(save_path), exist_ok=True)
                image.save(save_path)
                web_path = f"uploads/{filename}"
            else:
                web_path = None
            background = Background(name=name, image_path=web_path)
            db.session.add(background)
            db.session.commit()
            return redirect(url_for('gm.dashboard'))
    return redirect(url_for('gm.dashboard'))

@gm_bp.route('/set_background/<int:background_id>', methods=['POST'])
@login_required
def set_background(background_id):
    if current_user.role != 'gm':
        current_app.logger.warning(f"SECURITY: User {current_user.username} (ID: {current_user.id}) unauthorized attempt to set background.")
        abort(403)
    game_session = GameSession.query.first()
    if game_session:
        game_session.background_id = background_id
        game_session.bg_x_pos = 0.0
        game_session.bg_y_pos = 0.0
        game_session.bg_width = 100.0
        game_session.bg_height = 100.0
        db.session.commit()
        
        # Broadcast background change
        bg = Background.query.get(background_id)
        socketio.emit('background_changed', {
            'image_path': url_for('static', filename=bg.image_path) if bg else None
        }, room='battle_room')
        
    return jsonify({"status": "success"})

@gm_bp.route('/update_background_transform', methods=['POST'])
@login_required
def update_background_transform():
    if current_user.role != 'gm':
        current_app.logger.warning(f"SECURITY: User {current_user.username} (ID: {current_user.id}) unauthorized attempt to update background transform.")
        abort(403)
    game_session = GameSession.query.first()
    if game_session:
        data = request.get_json()
        game_session.bg_x_pos = data.get('x_pos', game_session.bg_x_pos)
        game_session.bg_y_pos = data.get('y_pos', game_session.bg_y_pos)
        game_session.bg_width = data.get('width', game_session.bg_width)
        game_session.bg_height = data.get('height', game_session.bg_height)
        db.session.commit()
        
        # Sync background across clients
        socketio.emit('background_updated', {
            'x_pos': game_session.bg_x_pos,
            'y_pos': game_session.bg_y_pos,
            'width': game_session.bg_width,
            'height': game_session.bg_height
        }, room='battle_room')
        
    return {"status": "success"}

@gm_bp.route('/delete_creature/<int:creature_id>', methods=['POST'])
@login_required
def delete_creature(creature_id):
    if current_user.role != 'gm':
        current_app.logger.warning(f"SECURITY: User {current_user.username} (ID: {current_user.id}) unauthorized attempt to delete creature.")
        abort(403)
    creature = Creature.query.get(creature_id)
    if creature and GameSession.query.first():
        db.session.delete(creature)
        db.session.commit()
    return redirect(url_for('gm.dashboard'))

@gm_bp.route('/delete_background/<int:background_id>', methods=['POST'])
@login_required
def delete_background(background_id):
    if current_user.role != 'gm':
        current_app.logger.warning(f"SECURITY: User {current_user.username} (ID: {current_user.id}) unauthorized attempt to delete background.")
        abort(403)
    background = Background.query.get(background_id)
    if background and GameSession.query.first():
        db.session.delete(background)
        db.session.commit()
    return redirect(url_for('gm.dashboard'))

@gm_bp.route('/start_battle', methods=['POST'])
@login_required
def start_battle():
    if current_user.role != 'gm':
        current_app.logger.warning(f"SECURITY: User {current_user.username} (ID: {current_user.id}) unauthorized attempt to start battle.")
        abort(403)
    game_session = GameSession.query.first()
    if game_session:
        if game_session.state == 'waiting':
            current_app.logger.info(f"GM {current_user.username} starting battle with GM-Led Initiative.")
            
            # 1. Roll Initiative (1d6)
            roll_result = random.randint(1, 6)
            if roll_result in [1, 2, 3]:
                winner = 'enemies'
                current_side = 'enemies'
            else:
                winner = 'party'
                current_side = 'party'
            
            # 2. Atomic State Update
            game_session.state = 'battle'
            game_session.current_round = 1
            game_session.initiative_result = roll_result
            game_session.initiative_winner = winner
            game_session.current_side = current_side
            game_session.initiative_roller_id = None
            
            db.session.commit()
            
            # 3. Broadcast to all clients
            socketio.emit('battle_started', {
                'result': roll_result, 
                'winner': winner
            }, room='battle_room')
            
            current_app.logger.info(f"Battle started. Roll: {roll_result}, Winner: {winner}")
            return jsonify({"status": "success"})
        else:
            current_app.logger.warning(f"GM {current_user.username} attempt to start battle failed: Already active.")
            return jsonify({"status": "error", "message": "Battle is already active"}), 400
    current_app.logger.warning(f"GM {current_user.username} attempt to start battle failed: No active session.")
    return jsonify({"status": "error", "message": "No active session found"}), 400

@gm_bp.route('/end_turn', methods=['POST'])
@login_required
def end_turn():
    if current_user.role != 'gm':
        current_app.logger.warning(f"SECURITY: User {current_user.username} (ID: {current_user.id}) unauthorized attempt to end turn.")
        abort(403)
    game_session = GameSession.query.first()
    if not game_session or game_session.state != 'battle':
        current_app.logger.warning(f"GM {current_user.username} attempt to end turn without active battle.")
        return jsonify({"status": "error", "message": "No active battle"}), 400

    if game_session.current_side is None:
        current_app.logger.warning(f"GM {current_user.username} attempt to end turn before initiative.")
        return jsonify({"status": "error", "message": "Initiative has not been rolled yet."}), 400

    old_side = game_session.current_side
    if game_session.current_side == 'party':
        game_session.current_side = 'enemies'
        # If enemies won initiative, round increments on party -> enemies
        if game_session.initiative_winner == 'enemies':
            game_session.current_round += 1
    else:
        game_session.current_side = 'party'
        # If party won initiative, round increments on enemies -> party
        if game_session.initiative_winner == 'party':
            game_session.current_round += 1

    # Reset all characters' turn_finished status
    from app.models import Character
    characters = Character.query.all()
    for char in characters:
        char.turn_finished = False

    db.session.commit()
    current_app.logger.info(f"GM {current_user.username} ended {old_side} turn. Now {game_session.current_side} turn. Round: {game_session.current_round}")
    socketio.emit('turn_changed', {'current_side': game_session.current_side, 'current_round': game_session.current_round}, room='battle_room')
    return jsonify({"status": "success", "current_round": game_session.current_round, "current_side": game_session.current_side})

@gm_bp.route('/reset_hp', methods=['POST'])
@login_required
def reset_hp():
    if current_user.role != 'gm':
        current_app.logger.warning(f"SECURITY: User {current_user.username} (ID: {current_user.id}) unauthorized attempt to reset HP.")
        abort(403)
    
    # 1. Reset all Characters to max HP
    characters = Character.query.all()
    for char in characters:
        char.current_hp = char.max_hp
        char.previous_hp = None
    
    # Instance-specific HP
    placed_creatures = PlacedCreature.query.all()
    for instance in placed_creatures:
        if instance.max_hp is not None:
            instance.current_hp = instance.max_hp
            instance.previous_hp = None
            
    db.session.commit()
    
    # 3. Notify clients to refresh HP and clear tracker
    # socketio.emit('hp_reset_all') # Replaced by individual emits for real-time sync
    socketio.emit('clear_throw_tracker', room='battle_room')
    
    # Real-time sync without reload
    for char in characters:
        socketio.emit('hp_updated', {
            'id': char.id,
            'type': 'character',
            'current_hp': char.current_hp,
            'max_hp': char.max_hp
        }, room='battle_room')
    for instance in placed_creatures:
        socketio.emit('hp_updated', {
            'id': instance.id,
            'type': 'creature',
            'current_hp': instance.current_hp,
            'max_hp': instance.max_hp
        }, room='battle_room')
    
    current_app.logger.info("GM reset all HP and cleared throw tracker.")
    return jsonify({"status": "success"})

@gm_bp.route('/finish_fight', methods=['POST'])
@login_required
def finish_fight():
    if current_user.role != 'gm':
        current_app.logger.warning(f"SECURITY: User {current_user.username} (ID: {current_user.id}) unauthorized attempt to finish fight.")
        abort(403)
    game_session = GameSession.query.first()
    if not game_session:
        current_app.logger.warning(f"GM {current_user.username} attempt to finish fight without active session.")
        return jsonify({"status": "error", "message": "No active session"}), 404

    try:
        current_app.logger.info(f"GM {current_user.username} finishing fight and clearing board.")
        # 1. Reset Session State to Nulls
        game_session.state = 'waiting'
        game_session.initiative_result = None
        game_session.initiative_winner = None
        game_session.initiative_roller_id = None
        game_session.current_round = None
        game_session.current_side = None
        game_session.background_id = None
        game_session.bg_x_pos = 0.0
        game_session.bg_y_pos = 0.0
        game_session.bg_width = 100.0
        game_session.bg_height = 100.0
        
        # 2. Clear the Board
        from app.models import PlacedCreature, Character
        PlacedCreature.query.filter_by(game_session_id=game_session.id).delete()
        
        # 3. Reset Character turn status
        characters = Character.query.all()
        for char in characters:
            char.turn_finished = False

        db.session.commit()

        # 4. Notify everyone ONLY AFTER successful commit
        socketio.emit('session_reset', {'reason': 'The GM has ended the battle.'}, room='battle_room')
        socketio.emit('session_destroyed', room='battle_room') # Force redirect to lobby/character select
        socketio.emit('clear_throw_tracker', room='battle_room') # Clear the dice log
        
        db.session.commit() # Ensure everything is saved before final return
        current_app.logger.info(f"Battle finished by GM {current_user.username}. Board cleared and session reset.")
        return jsonify({"status": "success"})
    except Exception as e:
        current_app.logger.error(f"Error finishing fight for GM {current_user.username}: {e}")
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500

@gm_bp.route('/kick_player/<int:character_id>', methods=['POST'])
@login_required
def kick_player(character_id):
    if current_user.role != 'gm':
        current_app.logger.warning(f"SECURITY: User {current_user.username} (ID: {current_user.id}) unauthorized attempt to kick player.")
        abort(403)
    
    # 1. Find the character
    character = Character.query.get(character_id)
    if not character:
        current_app.logger.warning(f"GM {current_user.username} attempt to kick non-existent character ID {character_id}.")
        return jsonify({"status": "error", "message": "Character not found"}), 404
    
    # 2. Notify the specific player to exit
    socketio.emit('kicked_from_battle', room=f"user_{character.user_id}")
    
    # 3. Log the action
    current_app.logger.info(f"GM {current_user.username} kicked character {character.name} (User ID: {character.user_id}) from battle. Room: user_{character.user_id}")
    
    return jsonify({"status": "success"})

@gm_bp.route('/promote_spectator/<int:user_id>', methods=['POST'])
@login_required
def promote_spectator(user_id):
    if current_user.role != 'gm':
        current_app.logger.warning(f"SECURITY: User {current_user.username} (ID: {current_user.id}) unauthorized attempt to promote spectator.")
        abort(403)
    
    # Check if slots are available (limit 4 for testing)
    from app.events.connection import connected_players
    active_char_ids = set(connected_players.values())
    if len(active_char_ids) >= 4:
        current_app.logger.warning(f"GM {current_user.username} attempt to promote spectator failed: Battle is full.")
        return jsonify({"status": "error", "message": "Battle is full. Kick someone first."}), 400
    
    # Notify the spectator they are promoted
    socketio.emit('promoted_to_player', room=f"user_{user_id}")
    
    current_app.logger.info(f"GM {current_user.username} promoted user ID {user_id} to player. Room: user_{user_id}")
    return jsonify({"status": "success"})

@gm_bp.route('/debug/snapshot', methods=['GET'])
@login_required
def debug_snapshot():
    if current_user.role != 'gm':
        current_app.logger.warning(f"SECURITY: User {current_user.username} (ID: {current_user.id}) unauthorized attempt to access debug snapshot.")
        abort(403)
    
    game_session = GameSession.query.first()
    characters = Character.query.all()
    placed_creatures = PlacedCreature.query.all()
    
    from app.events.connection import get_connected_user_ids
    connected_user_ids = list(get_connected_user_ids())
    
    snapshot = {
        "session": {
            "state": game_session.state if game_session else None,
            "round": game_session.current_round if game_session else None,
            "side": game_session.current_side if game_session else None,
            "initiative_result": game_session.initiative_result if game_session else None,
            "initiative_winner": game_session.initiative_winner if game_session else None,
            "initiative_roller_id": game_session.initiative_roller_id if game_session else None,
            "curtain_dropped": game_session.curtain_dropped if game_session else None
        },
        "characters": [
            {
                "id": c.id,
                "name": c.name,
                "user_id": c.user_id,
                "current_hp": c.current_hp,
                "max_hp": c.max_hp,
                "previous_hp": c.previous_hp,
                "turn_finished": c.turn_finished
            } for c in characters
        ],
        "board": [
            {
                "id": pc.id,
                "creature_name": pc.creature.name if pc.creature else "Unknown",
                "x": pc.x_pos,
                "y": pc.y_pos,
                "w": pc.width,
                "h": pc.height,
                "z": pc.z_index,
                "hp_visible": pc.hp_visible,
                "name_visible": pc.name_visible
            } for pc in placed_creatures
        ],
        "connections": {
            "count": len(connected_user_ids),
            "user_ids": connected_user_ids
        }
    }
    
    return jsonify(snapshot)
