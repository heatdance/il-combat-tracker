import pytest
from app.models import Character, GameSession
from app.extensions import db as _db
import app.events.connection as conn

def test_restart_resilience_clears_in_memory_state(app, db, auth_factory, simulate_restart):
    """Verify that simulate_restart clears in-memory socket state."""
    # 1. Setup a connected player
    c, u, cid = auth_factory('p1', character_name='C1')
    from app.extensions import socketio
    
    # Manually set referer to simulate being in battle
    c.environ_base['HTTP_REFERER'] = 'http://localhost/battle'
    sio = socketio.test_client(app, flask_test_client=c)
    
    # Verify they are in connected_players
    assert any(char_id == cid for char_id in conn.connected_players.values())
    
    # 2. Simulate restart
    simulate_restart()
    
    # 3. Verify in-memory state is cleared
    assert len(conn.connected_players) == 0
    assert len(conn.connected_spectators) == 0
    
def test_restart_resilience_logic(app, db, auth_factory, simulate_restart):
    """Verify that simulate_restart triggers the DB reset logic correctly."""
    # 1. Setup a game in progress
    with app.app_context():
        # Create a session in battle state
        session = GameSession(state='battle', current_side='party', current_round=2)
        _db.session.add(session)
        
        # Create a character who has finished their turn
        c, u, cid = auth_factory('p1', character_name='C1')
        char = Character.query.get(cid)
        char.turn_finished = True
        _db.session.commit()
        
        # Verify initial state
        assert GameSession.query.first().state == 'battle'
        assert Character.query.get(cid).turn_finished is True

    # 2. Simulate restart
    simulate_restart()

    # 3. Verify state after restart
    with app.app_context():
        # Session should be back to waiting
        session = GameSession.query.first()
        assert session.state == 'waiting'
        assert session.current_round == 1
        assert session.current_side is None
        
        # Character turn should be reset
        char = Character.query.get(cid)
        assert char.turn_finished is False
        
    # 4. Verify in-memory state is cleared
    assert len(conn.connected_players) == 0
    assert len(conn.connected_spectators) == 0
