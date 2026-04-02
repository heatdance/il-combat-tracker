from datetime import datetime, timedelta
from app.extensions import db, socketio
from app.models import GameSession, Character

def check_session_lifecycle(app):
    with app.app_context():
        game_session = GameSession.query.first()
        if game_session and game_session.state != 'waiting':
            if game_session.last_gm_activity:
                # Reset session if GM has been inactive for more than 5 minutes
                # Heartbeat from GM dashboard updates last_gm_activity every 30s
                if datetime.utcnow() - game_session.last_gm_activity > timedelta(minutes=5):
                    game_session.state = 'waiting'
                    game_session.curtain_dropped = False
                    game_session.initiative_result = None
                    game_session.initiative_roller_id = None
                    
                    # Reset all characters' turn_finished status
                    characters = Character.query.all()
                    for char in characters:
                        char.turn_finished = False
                    
                    db.session.commit()
                    socketio.emit('session_reset', {'reason': 'GM inactive for too long'})
