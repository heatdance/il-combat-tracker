import pytest
from app.events.battle import handle_roll_dice
from app.models import Character, User
from flask import session
from unittest.mock import patch, MagicMock
import re

@pytest.fixture
def mock_socketio():
    with patch('app.events.battle.socketio') as mock:
        yield mock

@pytest.fixture
def mock_emit():
    with patch('app.events.battle.emit') as mock:
        yield mock

def test_dice_validation_invalid_format(app, db, auth_factory, mock_emit, mock_socketio):
    """Scenario B: Submit invalid formats like 'abc', '1d', 'd'."""
    client, user, _ = auth_factory('test_player', role='player')
    
    with app.test_request_context():
        # Simulate being logged in and having a character selected
        from flask_login import login_user
        login_user(user)
        session['selected_character'] = 1 # Dummy ID
        
        # Test cases for invalid formats
        invalid_formulas = ['abc', '1d', 'd', '', None]
        
        for formula in invalid_formulas:
            mock_emit.reset_mock()
            mock_socketio.emit.reset_mock()
            
            handle_roll_dice({'formula': formula})
            
            # Assertions:
            # 1. Invalid strings must trigger an 'error' socket event to the sender.
            mock_emit.assert_called_once()
            args, kwargs = mock_emit.call_args
            assert args[0] == 'error'
            assert "Invalid dice formula" in args[1]['msg']
            
            # 2. Peers must NOT receive a 'dice_rolled' event for invalid inputs.
            # (socketio.emit is used for broadcasting to peers)
            for call in mock_socketio.emit.call_args_list:
                assert call[0][0] != 'dice_rolled'

def test_dice_validation_exceeding_limits(app, db, auth_factory, mock_emit, mock_socketio):
    """Scenario B: Submit values exceeding limits like '101d20'."""
    client, user, _ = auth_factory('test_player', role='player')
    
    with app.test_request_context():
        from flask_login import login_user
        login_user(user)
        
        # Test cases for limits
        limit_formulas = ['101d20', '1d1001', '0d6', '1d1']
        
        for formula in limit_formulas:
            mock_emit.reset_mock()
            mock_socketio.emit.reset_mock()
            
            handle_roll_dice({'formula': formula})
            
            mock_emit.assert_called_once()
            args, kwargs = mock_emit.call_args
            assert args[0] == 'error'
            assert "Invalid dice formula" in args[1]['msg']
            
            for call in mock_socketio.emit.call_args_list:
                assert call[0][0] != 'dice_rolled'

def test_dice_validation_valid_shorthand(app, db, auth_factory, mock_emit, mock_socketio):
    """Scenario A: Submit 'd6'. Verify normalization or expansion."""
    client, user, _ = auth_factory('test_player', role='player')
    
    with app.test_request_context():
        from flask_login import login_user
        login_user(user)
        
        handle_roll_dice({'formula': 'd6'})
        
        # Verify normalization to 1d6 and successful emission
        mock_socketio.emit.assert_called()
        found_dice_rolled = False
        for call in mock_socketio.emit.call_args_list:
            if call[0][0] == 'dice_rolled':
                found_dice_rolled = True
                data = call[0][1]
                assert data['formula'] == '1d6' # Normalized
                assert len(data['rolls']) == 1
        
        assert found_dice_rolled, "dice_rolled event was not emitted for shorthand 'd6'"

def test_dice_validation_valid_formula(app, db, auth_factory, mock_emit, mock_socketio):
    """Verify valid formula results in successful dice_rolled event."""
    client, user, _ = auth_factory('test_player', role='player')
    
    with app.test_request_context():
        from flask_login import login_user
        login_user(user)
        
        handle_roll_dice({'formula': '2d6'})
        
        # Assertions:
        # 1. Successful dice_rolled event broadcasted.
        mock_socketio.emit.assert_called()
        found_dice_rolled = False
        for call in mock_socketio.emit.call_args_list:
            if call[0][0] == 'dice_rolled':
                found_dice_rolled = True
                data = call[0][1]
                assert data['formula'] == '2d6'
                assert len(data['rolls']) == 2
                assert all(1 <= r <= 6 for r in data['rolls'])
                assert data['total'] == sum(data['rolls'])
        
        assert found_dice_rolled, "dice_rolled event was not emitted for valid formula"
