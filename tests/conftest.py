import pytest
import os
import sys

# Ensure app is in the path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.app import create_app
from app.extensions import db as _db
from app.models import User, GameSession

@pytest.fixture(scope='session')
def app():
    """Create and configure a new app instance for the entire test session."""
    app = create_app()
    app.config.update({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'WTF_CSRF_ENABLED': False,
        'SECRET_KEY': 'test-secret-key',
        'RATELIMIT_ENABLED': False
    })
    
    # Establish an application context before running the tests.
    with app.app_context():
        _db.create_all()
        yield app
        _db.drop_all()

@pytest.fixture(scope='function')
def db(app):
    """Create a fresh database for each test function."""
    with app.app_context():
        # _db.create_all() is already handled by app fixture for session scope,
        # but for function scope isolation we might want to clear tables.
        # However, many tests expect a clean state.
        _db.session.remove()
        _db.drop_all()
        _db.create_all()
        
        # Reset socket registries to ensure test isolation
        import app.events.connection as conn
        conn.connected_players.clear()
        conn.connected_spectators.clear()
        
        yield _db
        _db.session.remove()
        _db.drop_all()

@pytest.fixture(scope='function')
def client(app, db):
    """A test client for the app."""
    # Use a fresh client for each test to avoid session leakage
    return app.test_client()

@pytest.fixture(scope='function')
def runner(app):
    """A test runner for the app's Click commands."""
    return app.test_cli_runner()

@pytest.fixture
def auth(client):
    """Auth helper for tests."""
    class AuthActions:
        def __init__(self, client):
            self._client = client

        def login(self, username='testuser', password='password'):
            return self._client.post(
                '/login',
                data={'username': username, 'password': password},
                follow_redirects=True
            )

        def register(self, username='testuser', password='password'):
            return self._client.post(
                '/register',
                data={'username': username, 'password': password},
                follow_redirects=True
            )

        def logout(self):
            return self._client.get('/logout', follow_redirects=True)

    return AuthActions(client)

from werkzeug.security import generate_password_hash

@pytest.fixture
def auth_factory(app):
    """Factory to create and login users with their own test clients."""
    def _create_and_login(username, password='password', role='player', character_name=None):
        from app.models import User, Character
        from app.extensions import db as _db
        client = app.test_client()
        with app.app_context():
            password_hash = generate_password_hash(password)
            user = User(username=username, password_hash=password_hash, role=role, approved=True)
            _db.session.add(user)
            _db.session.commit()
            
            char_id = None
            if character_name:
                char = Character(name=character_name, user_id=user.id, max_hp=10, current_hp=10)
                _db.session.add(char)
                _db.session.commit()
                char_id = char.id
            
            # Use the client to login
            client.post('/login', data={'username': username, 'password': password}, follow_redirects=True)
            
            # Ensure the session is updated in the client
            if char_id:
                with client.session_transaction() as sess:
                    sess['selected_character'] = char_id
            
            return client, user, char_id
            
    return _create_and_login

@pytest.fixture
def simulate_restart(app):
    """
    Simulates a server restart by:
    1. Wiping in-memory SocketIO state (connected players/spectators).
    2. Re-running the application startup reset logic.
    """
    def _restart():
        import app.events.connection as conn
        from app.app import reset_game_state
        
        # 1. Wipe in-memory state
        conn.connected_players.clear()
        conn.connected_spectators.clear()
        
        # 2. Run the same reset logic found in app.py's create_app()
        reset_game_state(app)
                
    return _restart
