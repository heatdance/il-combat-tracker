import pytest
import time
import json
from flask_socketio import SocketIOTestClient
from app.extensions import db as _db, socketio
from app.models import User, GameSession, Character, Creature, PlacedCreature

@pytest.fixture(autouse=True)
def setup_db(app, db):
    """Ensure database is initialized for every test."""
    pass

@pytest.fixture
def gm_client(app, db):
    """Authenticated GM client."""
    client = app.test_client()
    client.post('/register', data={'username': 'gm_user', 'password': 'password'}, follow_redirects=True)
    with app.app_context():
        user = User.query.filter_by(username='gm_user').first()
        user.role = 'gm'
        user.approved = True
        db.session.commit()
    client.post('/login', data={'username': 'gm_user', 'password': 'password'}, follow_redirects=True)
    return client

@pytest.fixture
def player1_client(app, db):
    """Authenticated Player 1 client."""
    client = app.test_client()
    client.post('/register', data={'username': 'player1', 'password': 'password'}, follow_redirects=True)
    with app.app_context():
        user = User.query.filter_by(username='player1').first()
        user.approved = True
        db.session.commit()
    client.post('/login', data={'username': 'player1', 'password': 'password'}, follow_redirects=True)
    return client

def test_battle_lifecycle_start_finish(app, gm_client):
    """BW-05, BW-27-30: Verify battle start and finish flow."""
    with app.app_context():
        sess = GameSession.query.first()
        if not sess:
            sess = GameSession()
            _db.session.add(sess)
        sess.state = 'waiting'
        _db.session.commit()

        resp = gm_client.post('/start_battle')
        assert resp.status_code == 200
        assert GameSession.query.first().state == 'battle'

        resp = gm_client.post('/finish_fight')
        assert resp.status_code == 200
        sess = GameSession.query.first()
        assert sess.state == 'waiting'
        assert sess.current_round is None
        assert PlacedCreature.query.count() == 0

def test_hp_authorization(app, gm_client, player1_client):
    """BW-16, BW-17: Verify HP update authorization."""
    with app.app_context():
        p1 = User.query.filter_by(username='player1').first()
        p2_user = User(username='player2', password_hash='...', role='player', approved=True)
        _db.session.add(p2_user)
        _db.session.commit()
        
        char1 = Character(name='Char1', user_id=p1.id, max_hp=10, current_hp=10)
        char2 = Character(name='Char2', user_id=p2_user.id, max_hp=10, current_hp=10)
        _db.session.add_all([char1, char2])
        _db.session.commit()
        
        c1_id = char1.id
        c2_id = char2.id

    from app.events.battle import handle_update_hp
    
    with player1_client:
        player1_client.get('/characters')
        with app.test_request_context():
            from flask_login import login_user
            with app.app_context():
                user1 = User.query.filter_by(username='player1').first()
                login_user(user1)
                handle_update_hp({'id': c1_id, 'type': 'character', 'new_val': 5})
                assert Character.query.get(c1_id).current_hp == 5

    with player1_client:
        player1_client.get('/characters')
        with app.test_request_context():
            from flask_login import login_user
            with app.app_context():
                user1 = User.query.filter_by(username='player1').first()
                login_user(user1)
                handle_update_hp({'id': c2_id, 'type': 'character', 'new_val': 1})
                assert Character.query.get(c2_id).current_hp == 10

def test_dice_redaction(app, gm_client, player1_client):
    """BW-15: Verify GM private roll redaction logic."""
    # We'll use a single SocketIO client for the GM and check that 
    # the server-side logic (which we can call directly) produces 
    # the correct payloads for GM vs others.
    
    from app.events.battle import handle_roll_dice
    from flask_socketio import emit
    
    # Mock the emit to capture what's sent
    sent_emits = []
    def mock_emit(event, data, **kwargs):
        sent_emits.append({'event': event, 'data': data, 'kwargs': kwargs})

    with gm_client:
        gm_client.get('/dashboard')
        with app.test_request_context():
            from flask_login import login_user
            with app.app_context():
                gm_user = User.query.filter_by(username='gm_user').first()
                login_user(gm_user)
                
                # Patch socketio.emit and emit
                import app.events.battle
                original_socketio_emit = app.events.battle.socketio.emit
                original_emit = app.events.battle.emit
                app.events.battle.socketio.emit = mock_emit
                app.events.battle.emit = mock_emit
                
                try:
                    handle_roll_dice({'formula': '1d20', 'is_private': True})
                    
                    # Should have 2 emits: one for GM (full), one for others (redacted)
                    assert len(sent_emits) == 2
                    
                    # One should be full
                    full = next(e for e in sent_emits if e['data']['total'] != '?')
                    # One should be redacted
                    redacted = next(e for e in sent_emits if e['data']['total'] == '?')
                    
                    assert redacted['data']['formula'] == '???'
                    # Under Socket.IO, request.sid is set; in plain test_request_context it is None.
                    assert 'skip_sid' in redacted['kwargs']
                    
                finally:
                    app.events.battle.socketio.emit = original_socketio_emit
                    app.events.battle.emit = original_emit

def test_reset_hp(app, gm_client):
    """BW-34: Verify GM Reset HP."""
    with app.app_context():
        gm_user = User.query.filter_by(username='gm_user').first()
        char = Character(name='DamageTarget', max_hp=20, current_hp=5, user_id=gm_user.id)
        _db.session.add(char)
        _db.session.commit()
        
    resp = gm_client.post('/reset_hp')
    assert resp.status_code == 200
    with app.app_context():
        assert Character.query.filter_by(name='DamageTarget').first().current_hp == 20
