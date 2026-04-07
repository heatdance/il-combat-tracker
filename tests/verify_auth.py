import pytest
from flask import session
from app.models import User

def test_auth_navigation_links(client):
    """RDF-AUTH-P-01: Positive: login<->register links."""
    # Start at login
    response = client.get('/login')
    assert response.status_code == 200
    assert b'Login' in response.data
    assert b'Register' in response.data or b'href="/register"' in response.data

    # Navigate to register (simulated by GET)
    response = client.get('/register')
    assert response.status_code == 200
    assert b'Register' in response.data
    assert b'Login' in response.data or b'href="/login"' in response.data

def test_register_back_to_login(client):
    """INJ-AUTH-01: Positive: return to login from register."""
    response = client.get('/register')
    assert response.status_code == 200
    # Check for link back to login (copy is uppercase "LOGIN HERE"; href is /login)
    assert b'LOGIN' in response.data or b'href="/login"' in response.data
    
    response = client.get('/login')
    assert response.status_code == 200
    assert b'Login' in response.data

def test_login_page_load(client):
    """PB-PRE-001: Auth [PBF-01] /login."""
    response = client.get('/login')
    assert response.status_code == 200
    assert b'form' in response.data
    assert b'username' in response.data
    assert b'password' in response.data

def test_register_page_load(client):
    """PB-PRE-002: Auth [PBF-02] /register."""
    response = client.get('/register')
    assert response.status_code == 200
    assert b'form' in response.data
    assert b'username' in response.data
    assert b'password' in response.data

def test_create_account_flow(client, db):
    """PB-PRE-005: [PBF-03] Create account (canonical register)."""
    # 1. Submit registration
    response = client.post('/register', data={
        'username': 'newplayer',
        'password': 'password123'
    }, follow_redirects=True)
    
    # 2. Verify end of redirect chain is /login
    assert response.request.path == '/login'
    assert b'Please wait for approval' in response.data
    
    # 3. Verify DB state: user exists and is NOT approved
    user = User.query.filter_by(username='newplayer').first()
    assert user is not None
    assert user.approved is False
    assert user.role == 'player'

def test_unapproved_login_redirect(client, db, auth):
    """PB-PRE-007: [PBF-04] Unapproved login."""
    # 1. Register a user
    auth.register(username='pending_user', password='password')
    
    # 2. Attempt login
    response = client.post('/login', data={
        'username': 'pending_user',
        'password': 'password'
    }, follow_redirects=True)
    
    # 3. Verify redirect to /awaiting_approval
    assert response.request.path == '/awaiting_approval'
    assert b'data-testid="awaiting-approval-page"' in response.data
    
    # 4. Verify user is in DB and not approved
    user = User.query.filter_by(username='pending_user').first()
    assert user is not None
    assert user.approved is False

def test_approved_redirect_flow(client, db, auth):
    """PB-PRE-009: [PBF-05] Approved redirect."""
    # 1. Register and get to awaiting_approval
    auth.register(username='approved_user', password='password')
    user = User.query.filter_by(username='approved_user').first()
    
    # Simulate being on the awaiting_approval page
    with client.session_transaction() as sess:
        sess['pending_user_id'] = user.id
    
    # 2. GM approves the user
    # Need a GM to approve
    from werkzeug.security import generate_password_hash
    gm = User(username='gm', password_hash=generate_password_hash('password'), role='gm', approved=True)
    db.session.add(gm)
    db.session.commit()
    
    # Log in as GM
    client.post('/login', data={'username': 'gm', 'password': 'password'}, follow_redirects=True)
    
    # Approve the user
    response = client.post(f'/approve/{user.id}', follow_redirects=True)
    assert response.status_code == 200
    
    # 3. Verify user is now approved in DB
    assert User.query.get(user.id).approved is True
    
    # 4. Verify user can now log in and reach /characters
    client.get('/logout', follow_redirects=True)
    response = client.post('/login', data={
        'username': 'approved_user',
        'password': 'password'
    }, follow_redirects=True)
    
    assert response.request.path == '/characters'
    assert b'Characters' in response.data

def test_logout_clears_session(client, db, auth):
    """RDF-A4-P-01: A4 Positive: logout clears session."""
    # 1. Create and log in a user
    auth.register(username='logout_user', password='password')
    user = User.query.filter_by(username='logout_user').first()
    user.approved = True
    db.session.commit()
    
    client.post('/login', data={'username': 'logout_user', 'password': 'password'}, follow_redirects=True)
    
    # Verify logged in by checking access to a protected route
    response = client.get('/characters')
    assert response.status_code == 200
    assert b'data-testid="characters-list"' in response.data
    
    # 2. Perform logout
    response = client.get('/logout', follow_redirects=True)
    
    # 3. Verify redirect to /login and presence of login form
    assert response.request.path == '/login'
    assert b'data-testid="login-form"' in response.data
    
    # 4. Verify protected route redirects to login
    response = client.get('/characters', follow_redirects=True)
    assert response.request.path == '/login'
    assert b'data-testid="login-form"' in response.data
