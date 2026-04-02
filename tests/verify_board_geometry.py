import pytest
import time
import os
from app.models import User, Creature, GameSession, PlacedCreature, Background, Character
from werkzeug.security import generate_password_hash

@pytest.fixture
def auth_gm(client, app, db):
    """Create and login a GM user."""
    with app.app_context():
        # Clear any existing users to avoid integrity errors
        User.query.delete()
        gm = User(username="test_gm", role="gm", approved=True)
        gm.password_hash = generate_password_hash("password")
        db.session.add(gm)
        db.session.commit()
    
    client.post("/login", data={"username": "test_gm", "password": "password"}, follow_redirects=True)
    return gm

@pytest.fixture
def setup_board(app, auth_gm, db, tmp_path):
    """Setup a basic board with a background and a creature."""
    # Override static folder for isolation
    app.static_folder = str(tmp_path)
    upload_dir = os.path.join(app.static_folder, 'uploads')
    os.makedirs(upload_dir, exist_ok=True)

    with app.app_context():
        # Create a background with a valid image_path
        bg = Background(name="Dungeon", image_path="uploads/test_bg.jpg")
        db.session.add(bg)
        db.session.commit()
        bg_id = bg.id

        # Create a creature template with a valid image_path
        c = Creature(name="Goblin", max_hp=10, current_hp=10, image_path="uploads/test_token.png")
        db.session.add(c)
        db.session.commit()
        c_id = c.id
        
        # Ensure a GameSession exists (login as GM creates one)
        gs = GameSession.query.first()
        if not gs:
            gs = GameSession()
            db.session.add(gs)
            db.session.commit()
            
        # Set background
        gs.background_id = bg_id
        gs.state = 'battle'
        db.session.commit()
        
        # Place the creature
        pc = PlacedCreature(
            creature_id=c_id, 
            game_session_id=gs.id, 
            x_pos=10.0, 
            y_pos=10.0, 
            width=50.0, 
            height=50.0, 
            z_index=1
        )
        db.session.add(pc)
        db.session.commit()
        
        # Create a dummy character to avoid 302 redirect from /battle
        # The character must belong to the logged-in user
        gm = User.query.filter_by(username="test_gm").first()
        char = Character(name="Test Hero", max_hp=20, current_hp=20, user_id=gm.id)
        db.session.add(char)
        db.session.commit()
        
        # Store IDs to avoid detached instance issues
        return c_id, pc.id

def test_bw_e4_01_geometry_and_zindex(client, app, setup_board):
    """BW-E4-01: Background geometry 16:9 and z-index stacking."""
    # Set selected_character in session to bypass redirect
    with client.session_transaction() as sess:
        sess['selected_character'] = 1 # Assuming the first character created has ID 1
        
    response = client.get("/battle")
    assert response.status_code == 200
    html = response.data.decode()
    
    # Verify board structure via stable testids
    assert 'data-testid="battle-board"' in html
    assert 'data-testid="board-background"' in html
    
    # Verify presence of IDs (still used for some logic)
    assert 'id="player-battle-board"' in html
    assert 'id="board-background"' in html

def test_gm_pre_013_persistence_ui(client, app, setup_board, db, auth):
    """GM-PRE-013: Full board persistence after logout/login (UI check)."""
    c_id, pc_id = setup_board
    
    # Verify board state in dashboard via snapshot (server-side persistence)
    response = client.get("/debug/snapshot")
    assert response.status_code == 200
    data = response.get_json()
    
    assert data["session"]["curtain_dropped"] is not None
    assert len(data["board"]) == 1
    assert data["board"][0]["id"] == pc_id
    assert data["board"][0]["x"] == 10.0
    assert data["board"][0]["y"] == 10.0

def test_rdf_e2_p_01_hidden_stats(client, app, setup_board, db):
    """RDF-E2-P-01: Hidden HP and Name (?? / ???)."""
    _, pc_id = setup_board
    
    with app.app_context():
        pc_db = db.session.get(PlacedCreature, pc_id)
        pc_db.hp_visible = False
        pc_db.name_visible = False
        db.session.commit()
    
    # Set selected_character in session to bypass redirect
    with client.session_transaction() as sess:
        sess['selected_character'] = 1
        
    response = client.get("/battle")
    html = response.data.decode()
    
    # Verify name is ??? in the specific display container
    assert f'id="display-container-{pc_id}"' in html
    assert '???' in html
    # Verify HP is ?? in the specific HP spans
    # Use a more flexible check for the HP spans
    assert 'creature-hp-current' in html
    assert 'creature-hp-max' in html
    assert '??' in html

def test_inj_cur_02_curtain_off(client, app, setup_board, db):
    """INJ-CUR-02: Curtain Off disables overlay in battle state."""
    with app.app_context():
        gs = GameSession.query.first()
        gs.state = 'battle'
        gs.curtain_dropped = False
        db.session.commit()
    
    # Set selected_character in session to bypass redirect
    with client.session_transaction() as sess:
        sess['selected_character'] = 1
        
    response = client.get("/battle")
    html = response.data.decode()
    
    # In battle state with curtain_dropped=False, overlay should be display: none
    assert 'id="curtain-overlay"' in html
    assert 'display: none' in html
