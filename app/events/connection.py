from app.extensions import socketio, db
from flask import request, session, current_app
from flask_login import current_user
from flask_socketio import emit, join_room
from app.models import Character, GameSession, User
import random
from datetime import datetime

# ... existing code ...

@socketio.on('join_user_room')
def handle_join_user_room(data):
    user_id = data.get('user_id')
    if user_id:
        room = f"user_{user_id}"
        join_room(room)
        current_app.logger.info(f"Socket {request.sid} joined user room {room} (User: {current_user.id if current_user.is_authenticated else 'anon'})")
        print(f"Socket {request.sid} joined room {room}")
    
    # Also join the global battle room for real-time updates
    join_room('battle_room')
    current_app.logger.info(f"Socket {request.sid} joined global battle_room (User: {current_user.id if current_user.is_authenticated else 'anon'})")
    print(f"Socket {request.sid} joined battle_room")
    
    # If GM, join the gm_room
    if current_user.is_authenticated and current_user.role == 'gm':
        join_room('gm_room')
        current_app.logger.info(f"Socket {request.sid} joined gm_room (User: {current_user.id})")
        print(f"Socket {request.sid} joined gm_room")
    
    # Emit the updated list on any connection so GM gets it on refresh
    # We'll emit it only to the person who just connected, and to the GM room.
    socketio.emit('players_updated', {
        'players': get_connected_character_data(),
        'spectators': get_connected_spectator_data()
    }, to=request.sid)
    socketio.emit('players_updated', {
        'players': get_connected_character_data(),
        'spectators': get_connected_spectator_data()
    }, to='gm_room')
    # Also notify the battle room so everyone sees the new player
    socketio.emit('players_updated', {
        'players': get_connected_character_data(),
        'spectators': get_connected_spectator_data()
    }, to='battle_room', skip_sid=request.sid)
    
    # Real-time HP sync
    # When someone connects, we should also broadcast the current HP of all characters and creatures
    # to ensure they have the latest state if they missed any events.
    # Initial page load (Jinja) handles this.
    
    # DEBUG: Force join battle_room for everyone
    join_room('battle_room')

# Dictionary to track connected players and their selected characters
# request.sid -> char_id
connected_players = {}

# request.sid -> user_id
connected_spectators = {}

def get_connected_user_ids():
    """Returns a set of unique user IDs currently connected as players."""
    user_ids = set()
    # Use list() to avoid "dictionary changed size during iteration"
    for sid, char_id in list(connected_players.items()):
        char = Character.query.get(char_id)
        if char:
            user_ids.add(char.user_id)
    return user_ids

def get_connected_spectator_ids():
    """Returns a set of unique user IDs currently connected as spectators."""
    return set(connected_spectators.values())

def get_active_characters(include_char_id=None):
    unique_char_ids = set(connected_players.values())
    if include_char_id:
        unique_char_ids.add(include_char_id)
    if not unique_char_ids:
        return []
    return Character.query.filter(Character.id.in_(unique_char_ids)).all()

def get_connected_character_data():
    active_chars = get_active_characters()
    return [{
        'id': char.id,
        'name': char.name,
        'player_username': char.user.username if char.user else 'Unknown',
        'current_hp': char.current_hp,
        'max_hp': char.max_hp,
        'image_path': char.image_path,
        'has_frame': char.has_frame,
        'turn_finished': char.turn_finished
    } for char in active_chars]

def get_connected_spectator_data():
    unique_user_ids = get_connected_spectator_ids()
    if not unique_user_ids:
        return []
    users = User.query.filter(User.id.in_(unique_user_ids)).all()
    
    # We want to show if they have a character selected in their session
    # But we can't easily access other users' sessions here.
    # However, we can check if they have any characters at all.
    # For a better UI, we'll just return the username for now.
    return [{
        'id': user.id,
        'username': user.username
    } for user in users]

def reassign_initiative_roller(game_session):
    # OBSOLETE: Replaced by GM-Led Initiative
    return False

@socketio.on('connect')
def handle_connect(auth=None):
    if current_user.is_authenticated:
        game_session = GameSession.query.first()
        current_app.logger.info(f"Socket {request.sid} connected (User: {current_user.username}, ID: {current_user.id}, Role: {current_user.role})")
        
        # If they are on characters page, they should NOT be in connected_players
        # We check the referrer to see where they are connecting from
        is_characters_view = request.referrer and 'characters' in request.referrer
        is_spectator_view = request.referrer and 'spectator' in request.referrer
        
        # On server restart, we need to ensure a clean state.
        # Since connected_players/spectators are in-memory, they are already empty on restart.
        # However, if a client's socket reconnects automatically, it will trigger this.
        # We must ensure we don't trust the session's selected_character blindly if they are on /characters.
        
        if current_user.role == 'gm':
            if game_session:
                game_session.last_gm_activity = datetime.utcnow()
                db.session.commit()
        
        if current_user.role == 'player':
            # selected_character persistence ensures spectators 
            # can re-join as players if a slot opens up.
            char_id = session.get('selected_character')
            
            # On server restart, we need to ensure a clean state.
            # We check if the session has a 'session_id' that matches the current server start time.
            # Or simpler: we just check if they are on a page that SHOULD have them connected.
            is_lobby_view = request.referrer and 'lobby' in request.referrer
            is_battle_view = request.referrer and 'battle' in request.referrer
            
            # If they are on the characters page, we MUST NOT add them to connected_players,
            # even if they have a character selected in their session (from a previous session).
            if is_characters_view:
                current_app.logger.info(f"User {current_user.username} (ID: {current_user.id}) connected from character select. Not adding to active players.")
            elif char_id and (is_lobby_view or is_battle_view):
                # Only add to connected_players if they are actually on a game page
                active_char_ids = set(connected_players.values())
                
                # Check if this user already has an active session from another tab
                existing_sid = None
                for sid, cid in connected_players.items():
                    c = Character.query.get(cid)
                    if c and c.user_id == current_user.id:
                        existing_sid = sid
                        break
                
                if existing_sid:
                    # User already has a session. Replace the old SID with the new one.
                    # This prevents multi-tab duplication while allowing the latest tab to be active.
                    del connected_players[existing_sid]
                    connected_players[request.sid] = char_id
                    current_app.logger.info(f"Player {current_user.username} (ID: {current_user.id}) re-connected from new tab (SID: {request.sid}, replaced {existing_sid}).")
                elif len(active_char_ids) < 4:
                    connected_players[request.sid] = char_id
                    current_app.logger.info(f"Player {current_user.username} (ID: {current_user.id}) joined as player with character ID {char_id}.")
                    
                    character = Character.query.get(char_id)
                    if character:
                        current_app.logger.info(f"Character {character.name} (ID: {char_id}) HP on connect: {character.current_hp}/{character.max_hp}")
                        character.turn_finished = False
                        db.session.commit()
                else:
                    connected_spectators[request.sid] = current_user.id
                    current_app.logger.info(f"Player {current_user.username} (ID: {current_user.id}) joined as spectator (Limit reached).")
            elif is_spectator_view:
                connected_spectators[request.sid] = current_user.id
                current_app.logger.info(f"User {current_user.username} (ID: {current_user.id}) joined as spectator (Spectator View).")
            else:
                # Any other case (e.g. just logged in, or on a non-game page)
                # We don't add them to active lists.
                current_app.logger.info(f"User {current_user.username} (ID: {current_user.id}) connected from non-game view ({request.referrer}). Not adding to active players.")
        
        # Emit the updated list ONLY to the person who just connected, 
        # and to the GM room so the dashboard updates.
        # This prevents global re-renders for all players on every single connection.
        emit('players_updated', {
            'players': get_connected_character_data(),
            'spectators': get_connected_spectator_data()
        })
        # Also notify the GM dashboard
        socketio.emit('players_updated', {
            'players': get_connected_character_data(),
            'spectators': get_connected_spectator_data()
        }, room='gm_room')
        # Also notify the battle room so everyone sees the new player
        socketio.emit('players_updated', {
            'players': get_connected_character_data(),
            'spectators': get_connected_spectator_data()
        }, room='battle_room')
    else:
        current_app.logger.info(f"Socket {request.sid} connected (Anonymous)")

@socketio.on('disconnect')
def handle_disconnect(reason=None):
    # check_all_finished() is called on disconnect to ensure 
    # turn progression if the last un-finished player leaves.
    current_app.logger.info(f"Socket {request.sid} disconnected. Reason: {reason}")
    if request.sid in connected_players:
        char_id = connected_players[request.sid]
        character = Character.query.get(char_id)
        game_session = GameSession.query.first()
        
        # Remove them from connected players first so we don't pick them again
        del connected_players[request.sid]
        current_app.logger.info(f"Player {current_user.username if current_user.is_authenticated else 'anon'} disconnected: SID {request.sid}, Char {char_id}.")
        
        # Check if this user is still connected via another tab
        connected_user_ids = get_connected_user_ids()
        still_connected = (character and character.user_id in connected_user_ids)
        
        # Check if this user was the one supposed to roll initiative
        if game_session and game_session.state == 'battle' and game_session.initiative_result is None and character and game_session.initiative_roller_id == character.user_id:
            if not still_connected:
                # Reassign to someone else who IS connected
                reassign_initiative_roller(game_session)
            
        socketio.emit('players_updated', {
            'players': get_connected_character_data(),
            'spectators': get_connected_spectator_data()
        })
        
        # When a player disconnects, we need to check if the remaining active players
        # have all finished their turns. If so, we should progress the turn.
        from app.events.battle import check_all_finished
        check_all_finished()
    elif request.sid in connected_spectators:
        del connected_spectators[request.sid]
        current_app.logger.info(f"Spectator {current_user.username if current_user.is_authenticated else 'anon'} disconnected: SID {request.sid}.")
        socketio.emit('players_updated', {
            'players': get_connected_character_data(),
            'spectators': get_connected_spectator_data()
        })
