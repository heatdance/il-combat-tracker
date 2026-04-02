from app.extensions import socketio, db
from flask import session, request, current_app
from flask_login import current_user
from flask_socketio import emit
from app.models import Character, GameSession, Creature
import random
from app.events.connection import connected_players, get_connected_character_data, get_connected_spectator_data

def handle_roll_initiative():
    # OBSOLETE: Replaced by GM-Led Initiative in start_battle route
    current_app.logger.warning("Legacy handle_roll_initiative called and ignored.")
    return

def check_all_finished():
    """Helper to check if all connected players have finished their turns."""
    game_session = GameSession.query.first()
    if not game_session or game_session.state != 'battle' or game_session.current_side != 'party':
        return False
        
    active_char_ids = list(set(connected_players.values()))
    if not active_char_ids:
        return False
        
    uncompleted = Character.query.filter(
        Character.id.in_(active_char_ids),
        Character.turn_finished == False
    ).count()
    
    if uncompleted == 0:
        # Swap to enemies
        game_session.current_side = 'enemies'
        current_app.logger.info("All players finished turns. Auto-swapping to enemies.")
        
        # If initiative winner was enemies, round increments on party -> enemies
        if game_session.initiative_winner == 'enemies':
            game_session.current_round += 1
            
        characters = Character.query.all()
        for char in characters:
            char.turn_finished = False
            
        db.session.commit()
        socketio.emit('turn_changed', {'current_side': game_session.current_side, 'current_round': game_session.current_round}, room='battle_room')
        socketio.emit('players_updated', {
            'players': get_connected_character_data(),
            'spectators': get_connected_spectator_data()
        }, room='battle_room')
        return True
    return False

def handle_roll_dice(data):
    if current_user.role == 'gm':
        roller_name = 'GM'
    else:
        char_id = session.get('selected_character')
        if char_id:
            character = Character.query.get(char_id)
            roller_name = character.name if character else "Unknown Player"
        else:
            roller_name = "Unknown Player"

    is_private = data.get('is_private', False)
    formula = data.get('formula', '1d20')
    
    # Server-side Dice Roll Validation
    try:
        # Normalize shorthand (e.g., "d6" -> "1d6")
        if formula and isinstance(formula, str) and formula.startswith('d'):
            formula = '1' + formula

        if not formula or 'd' not in formula:
            raise ValueError("Invalid formula format")
        parts = formula.split('d')
        if len(parts) != 2:
            raise ValueError("Invalid formula format")
        count = int(parts[0])
        sides = int(parts[1])
        
        if count < 1 or count > 100:
            raise ValueError("Dice count must be between 1 and 100")
        if sides < 2 or sides > 1000:
            raise ValueError("Dice sides must be between 2 and 1000")
            
    except (ValueError, TypeError) as e:
        current_app.logger.warning(f"Invalid dice roll attempt by {roller_name}: {formula} - Error: {e}")
        emit('error', {'msg': f"Invalid dice formula: {str(e)}"})
        return
    
    full_data = {
        'formula': formula,
        'rolls': [],
        'total': 0,
        'roller': roller_name,
        'is_private': is_private
    }

    hidden_data = {
        'formula': '???',
        'rolls': ['?'],
        'total': '?',
        'roller': roller_name,
        'is_private': is_private
    }

    for _ in range(count):
        roll = random.randint(1, sides)
        full_data['rolls'].append(roll)
        full_data['total'] += roll

    if is_private == True and current_user.role == 'gm':
        # Send full data to the GM (the sender)
        emit('dice_rolled', full_data)
        # Send hidden data to everyone else
        socketio.emit('dice_rolled', hidden_data, skip_sid=getattr(request, 'sid', None))
    else:
        socketio.emit('dice_rolled', full_data)

def handle_update_hp(data):
    user = current_user
    entity_id = data.get('id')
    entity_type = data.get('type')
    hp_type = data.get('hp_type', 'current') # 'current' or 'max'
    new_val = data.get('new_val')
    
    if new_val is None:
        new_val = data.get('new_hp')

    if user.is_authenticated and user.role == 'gm':
        allowed = True
    elif user.is_authenticated and user.role == 'player' and entity_type == 'character':
        # Players can only edit their own character's HP
        entity = Character.query.get(entity_id)
        allowed = (entity and entity.user_id == user.id)
    else:
        allowed = False

    if not allowed:
        current_app.logger.warning(f"SECURITY: User {user.username if user.is_authenticated else 'anon'} (ID: {user.id if user.is_authenticated else 'anon'}) unauthorized attempt to update {entity_type} {entity_id} HP.")
        # If not allowed, we still emit an error to the sender
        sid = getattr(request, 'sid', None)
        socketio.emit('error', {'msg': 'You do not have permission to update this.'}, to=sid)
        return
    
    from app.models import PlacedCreature
    if entity_type == 'character':
        entity = Character.query.get(entity_id)
    elif entity_type == 'creature':
        # Target the specific instance (PlacedCreature) instead of the template
        entity = PlacedCreature.query.get(entity_id)

    if entity:
        if hp_type == 'current':
            current_app.logger.info(f"HP Update: {entity_type} {entity_id} ({getattr(entity, 'name', 'Unknown') if entity_type == 'character' else entity.creature.name}) current HP {entity.current_hp} -> {new_val} (User: {user.username if user.is_authenticated else 'anon'})")
            entity.previous_hp = entity.current_hp
            entity.current_hp = new_val
        elif hp_type == 'max':
            current_app.logger.info(f"HP Update: {entity_type} {entity_id} ({getattr(entity, 'name', 'Unknown') if entity_type == 'character' else entity.creature.name}) max HP {entity.max_hp} -> {new_val} (User: {user.username if user.is_authenticated else 'anon'})")
            entity.max_hp = new_val
        db.session.commit()
    else:
        current_app.logger.warning(f"User {user.username if user.is_authenticated else 'anon'} attempt to update non-existent {entity_type} ID {entity_id} HP.")

    print(f"Emitting hp_updated for {entity_type} {entity_id} to battle_room")
    socketio.emit('hp_updated', {
        'id': entity_id,
        'type': entity_type,
        'current_hp': entity.current_hp if entity else None,
        'max_hp': entity.max_hp if entity else None
    }, to='battle_room')

def handle_undo_hp(data):
    user = current_user
    entity_id = data.get('id')
    entity_type = data.get('type')
    
    if user.role == 'gm':
        allowed = True
    elif user.role == 'player' and entity_type == 'character':
        entity = Character.query.get(entity_id)
        allowed = (entity.user_id == user.id)
    else:
        allowed = False
    if not allowed:
        current_app.logger.warning(f"SECURITY: User {user.username if user.is_authenticated else 'anon'} (ID: {user.id if user.is_authenticated else 'anon'}) unauthorized attempt to undo {entity_type} {entity_id} HP.")
        emit('error', {'msg': 'You do not have permission to undo this.'})
        return
    
    from app.models import PlacedCreature
    if entity_type == 'character':
        entity = Character.query.get(entity_id)
    elif entity_type == 'creature':
        # Target the specific instance (PlacedCreature) instead of the template
        entity = PlacedCreature.query.get(entity_id)
    else:
        return
    
    if entity and entity.previous_hp is not None:
        current_app.logger.info(f"HP Undo: {entity_type} {entity_id} ({getattr(entity, 'name', 'Unknown') if entity_type == 'character' else entity.creature.name}) reverting {entity.current_hp} -> {entity.previous_hp} (User: {user.username if user.is_authenticated else 'anon'})")
        entity.current_hp = entity.previous_hp
        entity.previous_hp = None
        db.session.commit()
        socketio.emit('hp_updated', {
            'id': entity_id,
            'type': entity_type,
            'current_hp': entity.current_hp,
            'max_hp': entity.max_hp
        })
    else:
        current_app.logger.warning(f"User {user.username if user.is_authenticated else 'anon'} attempt to undo HP for {entity_type} ID {entity_id} failed: No previous HP.")

def handle_unmark_finished():
    if current_user.role != 'player':
        current_app.logger.warning(f"SECURITY: User {current_user.username if current_user.is_authenticated else 'anon'} unauthorized attempt to unmark finished.")
        return
    
    from flask import request
    char_id = connected_players.get(request.sid)
    if not char_id:
        return
        
    character = Character.query.get(char_id)
    if not character:
        return
        
    game_session = GameSession.query.first()
    if not game_session or game_session.state != 'battle' or game_session.current_side != 'party':
        return
        
    character.turn_finished = False
    db.session.commit()
    
    socketio.emit('character_unfinished', {'character_id': character.id, 'character_name': character.name}, room='battle_room')
    socketio.emit('players_updated', {
        'players': get_connected_character_data(),
        'spectators': get_connected_spectator_data()
    }, room='battle_room')

def handle_mark_finished():
    if current_user.role != 'player':
        current_app.logger.warning(f"SECURITY: User {current_user.username if current_user.is_authenticated else 'anon'} unauthorized attempt to mark finished.")
        return
    
    from flask import request
    char_id = connected_players.get(request.sid)
    if not char_id:
        current_app.logger.warning(f"Socket {request.sid} attempt to mark finished without active character.")
        return
        
    character = Character.query.get(char_id)
    if not character:
        current_app.logger.warning(f"Character ID {char_id} not found for socket {request.sid} when marking finished.")
        return
        
    game_session = GameSession.query.first()
    if not game_session or game_session.state != 'battle' or game_session.current_side != 'party':
        current_app.logger.warning(f"User {current_user.username} attempt to mark finished outside of party turn/battle.")
        return
        
    character.turn_finished = True
    db.session.commit()
    
    current_app.logger.info(f"Character {character.name} (ID: {character.id}, User: {current_user.username}) marked turn as finished.")
    socketio.emit('character_finished', {'character_id': character.id, 'character_name': character.name}, room='battle_room')
    socketio.emit('players_updated', {
        'players': get_connected_character_data(),
        'spectators': get_connected_spectator_data()
    }, room='battle_room')
    
    check_all_finished()

def handle_toggle_curtain():
    if current_user.role != 'gm':
        current_app.logger.warning(f"SECURITY: User {current_user.username if current_user.is_authenticated else 'anon'} unauthorized attempt to toggle curtain.")
        return
    game_session = GameSession.query.first()
    if game_session:
        game_session.curtain_dropped = not game_session.curtain_dropped
        db.session.commit()
        current_app.logger.info(f"GM {current_user.username} toggled curtain. Dropped: {game_session.curtain_dropped}")
        # Broadcast to ALL clients (including spectators)
        socketio.emit('curtain_toggled', {'curtain_dropped': game_session.curtain_dropped}, room='battle_room')
    else:
        current_app.logger.warning(f"GM {current_user.username} attempt to toggle curtain without active session.")
