import pytest
from io import BytesIO
from app.models import Creature, Background, PlacedCreature, GameSession

def test_background_crud(client, auth_factory, db):
    """Verify GM can add 2 backgrounds and delete 1 (GM-PRE-002)."""
    # 1. Setup GM
    gm_client, gm_user, _ = auth_factory('gm_user', role='gm')
    
    # Ensure session exists
    with gm_client.application.app_context():
        if not GameSession.query.first():
            db.session.add(GameSession(state='waiting'))
            db.session.commit()

    # 2. Add 2 Backgrounds
    for i in range(2):
        data = {
            'name': f'Test BG {i}',
            'image': (BytesIO(b"fake image"), f'bg{i}.png')
        }
        gm_client.post('/create_background', data=data, content_type='multipart/form-data')

    assert Background.query.count() == 2

    # 3. Delete 1 Background
    bg_to_delete = Background.query.first()
    gm_client.post(f'/delete_background/{bg_to_delete.id}')

    # 4. Assertions
    assert Background.query.count() == 1
    remaining_bg = Background.query.first()
    assert remaining_bg.id != bg_to_delete.id

def test_creature_crud(client, auth_factory, db):
    """Verify GM can add 2 creatures and delete 1 (GM-PRE-005)."""
    # 1. Setup GM
    gm_client, gm_user, _ = auth_factory('gm_user', role='gm')
    
    # Ensure session exists
    with gm_client.application.app_context():
        if not GameSession.query.first():
            db.session.add(GameSession(state='waiting'))
            db.session.commit()

    # 2. Add 2 Creatures
    for i in range(2):
        data = {
            'name': f'Test Creature {i}',
            'max_hp': 10,
            'portrait': (BytesIO(b"fake image"), f'creature{i}.png')
        }
        gm_client.post('/create_creature', data=data, content_type='multipart/form-data')

    assert Creature.query.count() == 2

    # 3. Delete 1 Creature
    creature_to_delete = Creature.query.first()
    gm_client.post(f'/delete_creature/{creature_to_delete.id}')

    # 4. Assertions
    assert Creature.query.count() == 1

def test_creature_deletion_safety(client, auth_factory, db):
    """Verify deleting a template does NOT delete placed instances (GM-PRE-005 logic check)."""
    # 1. Setup GM and Session
    gm_client, gm_user, _ = auth_factory('gm_user', role='gm')
    
    with gm_client.application.app_context():
        session = GameSession(state='waiting')
        db.session.add(session)
        
        # 2. Create Template
        template = Creature(name="Safety Test", max_hp=10)
        db.session.add(template)
        db.session.commit()
        
        # 3. Place Creature
        placed = PlacedCreature(
            game_session_id=session.id,
            creature_id=template.id,
            x_pos=50.0,
            y_pos=50.0,
            width=10.0,
            height=15.0,
            z_index=1,
            current_hp=10,
            max_hp=10
        )
        db.session.add(placed)
        db.session.commit()
        
        template_id = template.id
        placed_id = placed.id

    # 4. Delete Template via Route
    gm_client.post(f'/delete_creature/{template_id}')

    # 5. Assertions
    assert Creature.query.get(template_id) is None
    # PlacedCreature should still exist (orphaned or kept depending on DB constraints, 
    # but routes_gm.py doesn't explicitly delete them)
    assert PlacedCreature.query.get(placed_id) is not None
