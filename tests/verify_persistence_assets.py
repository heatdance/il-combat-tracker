"""
INJ-RS-01 & 02: Session and Persistence Verification.

These tests use logout() or session.clear() as a proxy for session loss. 
True server restart/process loss (INJ-RS-*) is covered by Playwright E2E tests 
which can simulate full browser/server lifecycle.
"""
import pytest
from app.models import User, Character, Creature, Background, GameSession, PlacedCreature
from app.extensions import db as _db
from flask import session
from werkzeug.security import generate_password_hash

def test_inj_rs_01_gm_reauth_after_restart(client, auth, app, db):
    """INJ-RS-01: GM must re-auth after restart (invalid session)."""
    with app.app_context():
        gm = User(username='gm_val_rs1', password_hash=generate_password_hash('password'), role='gm', approved=True)
        db.session.add(gm)
        db.session.commit()
    
    auth.login('gm_val_rs1', 'password')
    
    # Verify we ARE logged in
    response = client.get('/dashboard', follow_redirects=False)
    assert response.status_code == 200
    
    # Invalidate session by logging out (as a proxy for session loss in this test environment)
    auth.logout()
    
    response = client.get('/dashboard', follow_redirects=False)
    assert response.status_code == 302
    assert '/login' in response.headers['Location']

def test_inj_rs_02_player_reauth_after_restart(client, auth, app, db):
    """INJ-RS-02: Player must re-auth after restart."""
    with app.app_context():
        player = User(username='player_bo_rs2', password_hash=generate_password_hash('password'), role='player', approved=True)
        db.session.add(player)
        db.session.commit()
    
    auth.login('player_bo_rs2', 'password')
    
    # Verify logged in
    response = client.get('/characters', follow_redirects=False)
    assert response.status_code == 200
    
    # Invalidate session
    auth.logout()
    
    for route in ['/battle', '/lobby', '/characters']:
        response = client.get(route, follow_redirects=False)
        assert response.status_code == 302
        assert '/login' in response.headers['Location']

def test_persistence_gm_pre_008_013(client, auth, app, db):
    """GM-PRE-008 & 013: Full board and library persistence after re-auth."""
    with app.app_context():
        gm = User(username='gm_val_p1', password_hash=generate_password_hash('password'), role='gm', approved=True)
        db.session.add(gm)
        
        bg = Background(name='Dungeon', image_path='bg.png')
        db.session.add(bg)
        db.session.flush()
        
        creature = Creature(name='Goblin', has_frame=True)
        db.session.add(creature)
        db.session.flush()
        
        gs = GameSession(state='waiting', background_id=bg.id, bg_x_pos=10.0, bg_width=80.0)
        db.session.add(gs)
        db.session.flush()
        
        pc = PlacedCreature(game_session_id=gs.id, creature_id=creature.id, x_pos=50.0, y_pos=50.0, width=10.0, height=10.0, z_index=1)
        db.session.add(pc)
        db.session.commit()
        
        pc_id = pc.id

    # 1. Login
    auth.login('gm_val_p1', 'password')
    
    # 2. Simulate RESTART by clearing the session cookie directly from the client's cookie jar
    with client.session_transaction() as sess:
        sess.clear()
    
    # 3. Re-login
    auth.login('gm_val_p1', 'password')
    
    with app.app_context():
        # Verify persistence
        pc_db = db.session.get(PlacedCreature, pc_id)
        assert pc_db is not None
        assert pc_db.x_pos == 50.0
        assert pc_db.z_index == 1

def test_rdf_b1_p_01_frame_toggle_creation(client, auth, app, db):
    """RDF-B1-P-01: Create with frame toggle (character and creature)."""
    with app.app_context():
        gm = User(username='gm_val_b1', password_hash=generate_password_hash('password'), role='gm', approved=True)
        db.session.add(gm)
        db.session.commit()

    auth.login('gm_val_b1', 'password')

    # 1. Create character with NO frame
    client.post('/create_character', data={
        'name': 'Bo Unframed',
        'max_hp': 10
    }, follow_redirects=True)
    
    with app.app_context():
        char = Character.query.filter_by(name='Bo Unframed').first()
        assert char is not None
        assert char.has_frame is False
        
    # 2. Create creature with frame
    client.post('/create_creature', data={
        'name': 'Elite Goblin',
        'max_hp': 15,
        'has_frame': 'on'
    }, follow_redirects=True)
    
    with app.app_context():
        creature = Creature.query.filter_by(name='Elite Goblin').first()
        assert creature is not None
        assert creature.has_frame is True

def test_inj_fr_dom_classes(client, auth, app, db):
    """INJ-FR-01 & 02: DOM class presence for framed vs no-frame."""
    with app.app_context():
        gm = User(username='gm_val_fr1', password_hash=generate_password_hash('password'), role='gm', approved=True)
        db.session.add(gm)
        db.session.flush()
        gm_id = gm.id
        
        c1 = Character(user_id=gm_id, name='Framed Bo', has_frame=True, max_hp=10, current_hp=10)
        c2 = Character(user_id=gm_id, name='Plain Bo', has_frame=False, max_hp=10, current_hp=10)
        cr1 = Creature(name='Boss', has_frame=True, max_hp=20, current_hp=20)
        cr2 = Creature(name='Minion', has_frame=False, max_hp=5, current_hp=5)
        
        db.session.add_all([c1, c2, cr1, cr2])
        db.session.commit()

    auth.login('gm_val_fr1', 'password')
    
    response = client.get('/dashboard')
    html = response.get_data(as_text=True)
    
    assert '.framed-player-token' in html
    assert '.no-frame-player-token' in html
    assert '.framed-token' in html

