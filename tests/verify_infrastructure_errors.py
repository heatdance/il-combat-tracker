import pytest
import os
from io import BytesIO
from unittest.mock import patch
from sqlalchemy.exc import SQLAlchemyError
from app.models import Character

def test_db_unavailability_error_handler(client, auth_factory, db):
    """Scenario A: Simulate a locked or missing SQLite database."""
    # 1. Setup authenticated user
    client, user, _ = auth_factory('infra_user', role='player')
    
    # 2. Mock a database error during a request
    # We need to mock the actual query call that happens in the route.
    # In routes_player.py, it calls current_user.characters which is a relationship.
    # We can mock the db.session.execute or similar if needed.
    # Let's mock the Character.query.filter_by since it's used in many places.
    with patch('app.routes_player.Character.query') as mock_query:
        # Make the query raise a SQLAlchemyError
        mock_query.filter_by.side_effect = SQLAlchemyError("Database is locked")
        mock_query.all.side_effect = SQLAlchemyError("Database is locked")
        
        # 3. Perform an action that triggers the query
        # We'll use create_character POST with a duplicate name to trigger a query
        response = client.post('/create_character', data={'name': 'Test', 'max_hp': '10'}, follow_redirects=True)
        
        # 4. Assertions
        # The global error handler in app/app.py:153 should catch this
        assert response.status_code == 500
        assert b"A database error occurred" in response.data

def test_oversized_upload_limit(app, client, auth_factory, db):
    """Scenario B: Attempt to upload a file exceeding the limit."""
    # 1. Setup authenticated user
    client, user, _ = auth_factory('upload_user', role='player')
    
    # 2. Configure a small limit for testing if not already set
    # Flask default is unlimited unless MAX_CONTENT_LENGTH is set.
    # We'll set it temporarily to 1MB for this test.
    app.config['MAX_CONTENT_LENGTH'] = 1 * 1024 * 1024 # 1MB
    
    # 3. Create a 2MB "file"
    large_file_data = b"0" * (2 * 1024 * 1024)
    data = {
        'name': 'Big Token',
        'max_hp': '10',
        'portrait': (BytesIO(large_file_data), 'large.png')
    }
    
    # 4. POST to /create_character
    response = client.post('/create_character', data=data, content_type='multipart/form-data', follow_redirects=True)
    
    # 5. Assertions
    # Flask/Werkzeug should return 413 Request Entity Too Large
    assert response.status_code == 413
    
    # 6. Verify no file was saved (though at 413 it shouldn't even reach the route)
    upload_dir = os.path.join(app.static_folder, 'uploads')
    if os.path.exists(upload_dir):
        files = os.listdir(upload_dir)
        # Filter for any files that might have been created by this test (unlikely)
        assert not any('large.png' in f for f in files)

def test_invalid_upload_format_handling(client, auth_factory, db):
    """Scenario B: Attempt to upload an invalid format."""
    # 1. Setup authenticated user
    client, user, _ = auth_factory('format_user', role='player')
    
    # 2. Create a non-image file
    invalid_file_data = b"This is not an image"
    data = {
        'name': 'Text Token',
        'max_hp': '10',
        'portrait': (BytesIO(invalid_file_data), 'test.txt')
    }
    
    # 3. POST to /create_character
    # save_portrait() saves the raw bytes when there is no crop_data (no PIL validation on type).
    response = client.post('/create_character', data=data, content_type='multipart/form-data', follow_redirects=True)
    
    assert response.status_code == 200
    assert response.request.path == '/characters'
    with client.application.app_context():
        char = Character.query.filter_by(name='Text Token').first()
        assert char is not None
        assert char.image_path
        assert char.image_path.startswith('uploads/')
        assert char.image_path.endswith('.txt')
