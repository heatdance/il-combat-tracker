import pytest
import time
import os
import sys
from pathlib import Path

# Ensure app is in the path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.extensions import db as _db
from app.models import User, Character, GameSession

def test_bw_hp_01_undo_hp(app, db):
    """BW-HP-01: HP undo restores prior HP."""
    with app.app_context():
        # Setup GM
        gm = User(username='gm_hp1', password_hash='hash', role='gm', approved=True)
        db.session.add(gm)
        db.session.flush()
        char = Character(name='PlayerA_hp1', max_hp=10, current_hp=10, user_id=gm.id)
        db.session.add(char)
        db.session.commit()
        
        char_id = char.id
        # Re-fetch to bind to current session
        gm = User.query.filter_by(username='gm_hp1').first()

        from app.events.battle import handle_update_hp, handle_undo_hp
        from flask_login import login_user
        
        # 1. GM edits HP: 10 -> 5
        with app.test_request_context():
            login_user(gm)
            handle_update_hp({'id': char_id, 'type': 'character', 'hp_type': 'current', 'new_val': 5})
            
            char = Character.query.get(char_id)
            assert char.current_hp == 5
            assert char.previous_hp == 10
            
            # 2. GM Undos
            handle_undo_hp({'id': char_id, 'type': 'character'})
            db.session.refresh(char)
            assert char.current_hp == 10
            assert char.previous_hp is None

def test_bw_hp_02_ko_dead_overlays(app, db):
    """BW-HP-02: KO/DEAD state transitions."""
    with app.app_context():
        gm = User(username='gm_hp2', password_hash='hash', role='gm', approved=True)
        db.session.add(gm)
        db.session.flush()
        char = Character(name='PlayerB_hp2', max_hp=5, current_hp=5, user_id=gm.id)
        db.session.add(char)
        db.session.commit()
        
        char_id = char.id
        gm = User.query.filter_by(username='gm_hp2').first()

        from app.events.battle import handle_update_hp
        from flask_login import login_user
        with app.test_request_context():
            login_user(gm)
            
            # KO at 0
            handle_update_hp({'id': char_id, 'type': 'character', 'new_val': 0})
            char = Character.query.get(char_id)
            assert char.current_hp == 0
            
            # DEAD at -1
            handle_update_hp({'id': char_id, 'type': 'character', 'new_val': -1})
            db.session.refresh(char)
            assert char.current_hp == -1

def test_bw_b3_01_no_edit_during_battle(app, db, auth):
    """BW-B3-01: Edit character during battle is forbidden."""
    client = app.test_client()
    # auth.login already uses a client, but we need to use THIS client
    auth.register(username='player_b3', password='password')
    with app.app_context():
        user = User.query.filter_by(username='player_b3').first()
        user.approved = True
        db.session.commit()
        user_id = user.id

    client.post('/login', data={'username': 'player_b3', 'password': 'password'}, follow_redirects=True)

    with app.app_context():
        char = Character(name='PlayerA_b3', max_hp=10, current_hp=10, user_id=user_id)
        db.session.add(char)
        db.session.commit()
        char_id = char.id
        
        gs = GameSession(state='battle')
        db.session.add(gs)
        db.session.commit()

    with client:
        # We need to ensure the character is in the session for the redirect to /characters to work
        with client.session_transaction() as sess:
            sess['selected_character'] = char_id
        
        response = client.get(f'/character/{char_id}/edit', follow_redirects=True)
        assert response.status_code == 200
        assert b"You cannot edit your character during a battle." in response.data

def test_bw_23_auto_switch_turn(app, db):
    """BW-23: Auto switch to enemies when all party finished."""
    with app.app_context():
        gm = User(username='gm_bw23', role='gm', approved=True, password_hash='hash')
        p1 = User(username='p1_bw23', role='player', approved=True, password_hash='hash')
        p2 = User(username='p2_bw23', role='player', approved=True, password_hash='hash')
        db.session.add_all([gm, p1, p2])
        db.session.commit()
        
        c1 = Character(name='C1_bw23', user_id=p1.id, max_hp=10, current_hp=10, turn_finished=False)
        c2 = Character(name='C2_bw23', user_id=p2.id, max_hp=10, current_hp=10, turn_finished=False)
        db.session.add_all([c1, c2])
        
        gs = GameSession(state='battle', current_side='party', initiative_winner='party', current_round=1)
        db.session.add(gs)
        db.session.commit()

        c1_id = c1.id
        c2_id = c2.id

        # Re-fetch
        p1 = User.query.filter_by(username='p1_bw23').first()
        p2 = User.query.filter_by(username='p2_bw23').first()

        from app.events.battle import handle_mark_finished
        from app.events.connection import connected_players
        from flask_login import login_user
        from flask import request
        
        # Simulate sockets for p1 and p2
        connected_players['sid1'] = c1_id
        connected_players['sid2'] = c2_id
        
        with app.test_request_context():
            # Player 1 marks finished
            login_user(p1)
            request.sid = 'sid1'
            handle_mark_finished()
            
            sess = GameSession.query.first()
            assert sess.current_side == 'party'
            
            # Player 2 marks finished -> Auto switch
            login_user(p2)
            request.sid = 'sid2'
            handle_mark_finished()
            
            db.session.refresh(sess)
            assert sess.current_side == 'enemies'

def test_bw_21_round_increment_enemies_winner(app, db):
    """BW-21: Round increments on party -> enemies if enemies won initiative."""
    with app.app_context():
        gs = GameSession(state='battle', current_side='party', initiative_winner='enemies', current_round=1)
        db.session.add(gs)
        gm = User(username='gm_bw21', role='gm', approved=True, password_hash='hash')
        db.session.add(gm)
        db.session.commit()
        
        gm = User.query.filter_by(username='gm_bw21').first()

        from app.routes_gm import end_turn
        from flask_login import login_user
        with app.test_request_context():
            login_user(gm)
            end_turn()
            
            sess = GameSession.query.first()
            assert sess.current_side == 'enemies'
            assert sess.current_round == 2

