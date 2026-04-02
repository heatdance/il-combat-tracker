import os
import pytest
import io
from app.models import User, Character, GameSession
from flask import url_for
from pathlib import Path

def get_asset_path(filename):
    """Get absolute path to a test asset."""
    return os.path.join(os.path.dirname(__file__), 'assets', filename)

def test_inj_fs_01_static_uploads_exists(app):
    """INJ-FS-01: Verify static/uploads exists and is writable."""
    upload_dir = os.path.join(app.static_folder, 'uploads')
    assert os.path.exists(upload_dir), f"Upload directory {upload_dir} does not exist"
    assert os.path.isdir(upload_dir), f"{upload_dir} is not a directory"
    
    # Test writability
    test_file = os.path.join(upload_dir, '.write_test')
    try:
        with open(test_file, 'w') as f:
            f.write('test')
        os.remove(test_file)
    except Exception as e:
        pytest.fail(f"Upload directory {upload_dir} is not writable: {e}")

def test_inj_fs_02_instance_exists(app):
    """INJ-FS-02: Verify instance/ exists and site.db is writable."""
    instance_dir = app.instance_path
    assert os.path.exists(instance_dir), f"Instance directory {instance_dir} does not exist"
    
    # site.db should exist because of the db fixture in conftest.py
    db_path = os.path.join(instance_dir, 'site.db')
    # In tests we use in-memory DB by default in conftest.py, 
    # but the requirement asks to verify the instance folder.
    # If the app is configured for a file DB, we check it.
    if 'sqlite:///' in app.config['SQLALCHEMY_DATABASE_URI'] and ':memory:' not in app.config['SQLALCHEMY_DATABASE_URI']:
        assert os.path.exists(db_path), f"Database file {db_path} does not exist"
        assert os.access(db_path, os.W_OK), f"Database file {db_path} is not writable"

def test_inj_fs_03_portrait_write(client, auth, app, db, tmp_path):
    """INJ-FS-03: Verify portrait write to disk on character creation."""
    # Override static folder for isolation
    app.static_folder = str(tmp_path)
    upload_dir = os.path.join(app.static_folder, 'uploads')
    os.makedirs(upload_dir, exist_ok=True)

    # 1. Setup: Register and login an approved player
    auth.register(username='player1', password='password')
    with app.app_context():
        user = User.query.filter_by(username='player1').first()
        user.approved = True
        user.role = 'player'
        db.session.commit()
    
    auth.login(username='player1', password='password')
    
    # 2. Action: Create character with a real test asset
    asset_path = get_asset_path('character.png')
    with open(asset_path, 'rb') as f:
        data = {
            'name': 'Test Hero',
            'max_hp': '10',
            'portrait': (f, 'character.png'),
            'has_frame': 'on'
        }
        response = client.post('/create_character', data=data, content_type='multipart/form-data', follow_redirects=True)
    
    assert response.status_code == 200
    
    # 3. Verify: Check DB and Filesystem
    with app.app_context():
        char = Character.query.filter_by(name='Test Hero').first()
        assert char is not None
        assert char.image_path is not None
        assert char.image_path.startswith('uploads/')
        
        full_path = os.path.join(app.static_folder, char.image_path)
        assert os.path.exists(full_path), f"Portrait file {full_path} was not created on disk"

def test_inj_fs_04_portrait_cleanup(client, auth, app, db, tmp_path):
    """INJ-FS-04: Verify portrait is deleted when character is deleted."""
    # Override static folder for isolation
    app.static_folder = str(tmp_path)
    upload_dir = os.path.join(app.static_folder, 'uploads')
    os.makedirs(upload_dir, exist_ok=True)

    # 1. Setup: User with character and portrait
    auth.register(username='player2', password='password')
    with app.app_context():
        user = User.query.filter_by(username='player2').first()
        user.approved = True
        user.role = 'player'
        db.session.commit()
        user_id = user.id
    
    auth.login(username='player2', password='password')
    
    # Create character manually to ensure file exists
    filename = "test_cleanup.png"
    file_path = os.path.join(upload_dir, filename)
    with open(file_path, 'wb') as f:
        f.write(b"fake image")
    
    with app.app_context():
        char = Character(name='Cleanup Hero', max_hp=10, current_hp=10, user_id=user_id, image_path=f"uploads/{filename}")
        db.session.add(char)
        db.session.commit()
        char_id = char.id
    
    # 2. Action: Delete character
    # Ensure session state is not 'battle'
    with app.app_context():
        gs = GameSession.query.first()
        if not gs:
            gs = GameSession(state='waiting')
            db.session.add(gs)
        else:
            gs.state = 'waiting'
        db.session.commit()

    response = client.post(f'/character/{char_id}/delete', follow_redirects=True)
    assert response.status_code == 200
    
    # 3. Verify: File is gone
    assert not os.path.exists(file_path), f"Portrait file {file_path} still exists after character deletion"
    with app.app_context():
        assert Character.query.get(char_id) is None

