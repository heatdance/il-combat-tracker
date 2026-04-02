import pytest
from app.models import User, GameSession
from flask import session

def test_session_cookie_persistence_defect(client, db):
    """
    INJ-ERR-GM-01: Verify that deleting the session cookie actually revokes access.
    This test reproduces the reported defect where the test client occasionally 
    retains authenticated access even after cookie deletion.
    """
    # 1. Setup: Create and login a GM
    from werkzeug.security import generate_password_hash
    gm = User(username='chaos_gm', password_hash=generate_password_hash('password'), role='gm', approved=True)
    db.session.add(gm)
    db.session.commit()
    
    # Login
    client.post('/login', data={'username': 'chaos_gm', 'password': 'password'}, follow_redirects=True)
    
    # Verify access to dashboard
    response = client.get('/dashboard')
    assert response.status_code == 200
    assert b'Dashboard' in response.data
    
    # 2. Action: Perform logout
    client.get('/logout', follow_redirects=True)
    
    # 3. Verify: Access should now be denied/redirected
    # Using follow_redirects=False to see the 302 to login
    response = client.get('/dashboard', follow_redirects=False)
    
    # If the defect exists, this might return 200 instead of 302
    assert response.status_code == 302
    assert '/login' in response.headers['Location']
    
    # Double check with follow_redirects
    response = client.get('/dashboard', follow_redirects=True)
    assert response.request.path == '/login'
    assert b'Login' in response.data

def test_unauthorized_dashboard_access(client, db):
    """Verify that a non-logged in user cannot access the dashboard."""
    client.get('/logout', follow_redirects=True)
    response = client.get('/dashboard', follow_redirects=True)
    assert response.request.path == '/login'
