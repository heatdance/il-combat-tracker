import pytest
import os
import sys
from unittest.mock import patch

# Ensure app is in the path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.app import create_app
from app.extensions import db as _db, socketio
from app.models import User, Character, GameSession, PlacedCreature
import app.events.connection as conn

@pytest.fixture(scope='session')
def app():
    """Create and configure a new app instance for the entire test session."""
    app = create_app()
    app.config.update({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'WTF_CSRF_ENABLED': False,
        'SECRET_KEY': 'test-secret-key',
        'RATELIMIT_ENABLED': False
    })
    
    with app.app_context():
        _db.create_all()
        yield app
        _db.drop_all()

@pytest.fixture(scope='function')
def db(app):
    """Create a fresh database for each test function."""
    with app.app_context():
        _db.session.remove()
        _db.drop_all()
        _db.create_all()
        # Reset socket registries
        conn.connected_players.clear()
        conn.connected_spectators.clear()
        yield _db
        _db.session.remove()
        _db.drop_all()

def test_sm_init_02_roster_sync_4_players(app, db, auth_factory):
    """SM-INIT-02: 4 players max, 5th is spectator."""
    clients = []
    users = []
    chars = []
    
    # Create 5 players
    for i in range(5):
        # Use distinct usernames to avoid unique constraint issues
        c, u, cid = auth_factory(f'p_init_{i}', character_name=f'Char_init_{i}')
        clients.append(c)
        users.append(u)
        chars.append(cid)

    # Connect them one by one
    sio_clients = []
    for i in range(5):
        # Ensure each client has its own session by simulating a fresh request context
        with app.test_request_context('/battle'):
            from flask_login import login_user
            login_user(users[i])
            # Use environ_base to set HTTP_REFERER for the test client
            clients[i].environ_base['HTTP_REFERER'] = 'http://localhost/battle'
            sio = socketio.test_client(app, flask_test_client=clients[i])
            assert sio.is_connected()
            sio_clients.append(sio)
    
    # Verify connected_players and connected_spectators
    # Now that we use distinct users, the 4-player limit should be enforced.
    assert len(conn.connected_players) == 4
    assert len(conn.connected_spectators) == 1

def test_sm_turn_01_auto_turn_on_disconnect(app, db, auth_factory):
    """SM-TURN-01: Auto-turn on disconnect (3/4 finished, 4th drops)."""
    # 1. Setup session in battle state
    with app.app_context():
        gs = GameSession.query.first()
        if not gs:
            gs = GameSession(state='battle', current_side='party', current_round=1)
            db.session.add(gs)
        else:
            gs.state = 'battle'
            gs.current_side = 'party'
        db.session.commit()

    # 2. Setup 4 players
    sio_clients = []
    player_chars = []
    for i in range(4):
        c, u, cid = auth_factory(f'p{i}', character_name=f'C{i}')
        c.environ_base['HTTP_REFERER'] = 'http://localhost/battle'
        sio = socketio.test_client(app, flask_test_client=c)
        sio_clients.append(sio)
        player_chars.append(cid)

    # 3. Mark 3 players as finished
    with app.app_context():
        for i in range(3):
            char = Character.query.get(player_chars[i])
            char.turn_finished = True
        db.session.commit()

    # 4. Disconnect the 4th player
    sio_clients[3].disconnect()

    # 5. Verify turn changed to enemies
    with app.app_context():
        gs = GameSession.query.first()
        assert gs.current_side == 'enemies'

def test_sm_mid_02_promote_spectator(app, db, auth_factory):
    """SM-MID-02: Promote spectator mid-battle."""
    # 1. Setup GM
    gm_client, gm_user, _ = auth_factory('gm_mid02', role='gm')
    
    # 2. Setup 4 players (full)
    for i in range(4):
        c, u, cid = auth_factory(f'full_p{i}_mid02', character_name=f'FullC{i}_mid02')
        with app.app_context():
            char = Character.query.get(cid)
            char.user_id = u.id
            db.session.commit()
        c.environ_base['HTTP_REFERER'] = 'http://localhost/battle'
        with app.test_request_context('/battle'):
            from flask_login import login_user
            login_user(u)
            socketio.test_client(app, flask_test_client=c)
    
    # 3. Setup 1 spectator
    spec_client, spec_user, spec_char_id = auth_factory('spec_mid02', character_name='SpecChar_mid02')
    spec_client.environ_base['HTTP_REFERER'] = 'http://localhost/battle'
    with app.test_request_context('/battle'):
        from flask_login import login_user
        login_user(spec_user)
        sio_spec = socketio.test_client(app, flask_test_client=spec_client)
    
    # Join user room to receive promotion event
    sio_spec.emit('join_user_room', {'user_id': spec_user.id})
    sio_spec.get_received() # Clear join event

    # 4. Disconnect one player to open a slot
    sid_to_remove = list(conn.connected_players.keys())[0]
    del conn.connected_players[sid_to_remove]

    # 5. GM promotes spectator
    with app.test_request_context('/promote_spectator'):
        from flask_login import login_user
        login_user(gm_user)
        response = gm_client.post(f'/promote_spectator/{spec_user.id}', follow_redirects=True)
    
    assert response.status_code == 200
    assert b'unauthorized' not in response.data.lower()

    # 6. Verify spectator received 'promoted_to_player' event
    received = sio_spec.get_received()
    
    if not any(m['name'] == 'promoted_to_player' for m in received):
        import time
        time.sleep(0.1)
        received += sio_spec.get_received()
        
    assert any(m['name'] == 'promoted_to_player' for m in received), f"Spectator did not receive promotion event. Received: {received}"

