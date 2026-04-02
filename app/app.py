import os
from dotenv import load_dotenv
from flask import Flask, render_template, redirect, url_for, request
from flask_login import current_user
from app.extensions import db, login_manager, socketio, limiter, setup_logging
import time
from app.models import User

# Import Blueprints
from app.routes_auth import auth_bp
from app.routes_player import player_bp
from app.routes_gm import gm_bp

load_dotenv()

def reset_game_state(flask_app):
    """Resets persistent in-game state in the database on server start or restart."""
    from app.models import Character, GameSession
    with flask_app.app_context():
        try:
            # Reset all characters to not finished
            Character.query.update({Character.turn_finished: False})
            
            # Reset active session if it exists
            session_record = GameSession.query.first()
            if session_record:
                session_record.state = 'waiting'
                session_record.initiative_result = None
                session_record.initiative_winner = None
                session_record.current_round = 1
                session_record.current_side = None
                
            db.session.commit()
            flask_app.logger.info("Game state reset: character turn statuses and game session state.")
        except Exception as e:
            flask_app.logger.error(f"Error resetting game state: {e}")
            db.session.rollback()

def create_app():
    # Replace hardcoded workspace_root with dynamic base_dir
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    instance_path = os.path.join(base_dir, 'instance')
    static_folder = os.path.join(base_dir, 'app', 'static')
    
    # Create Flask app, initialize configs
    flask_app = Flask(__name__, instance_path=instance_path, static_folder=static_folder)
    
    # Use absolute path for DB to avoid any ambiguity
    db_path = os.path.abspath(os.path.join(instance_path, 'site.db'))
    # Ensure the path uses forward slashes for SQLAlchemy compatibility
    db_uri = f"sqlite:///{db_path.replace(os.sep, '/')}"
    flask_app.logger.info(f"DEBUG: Using database at: {db_uri}")
    flask_app.config['SQLALCHEMY_DATABASE_URI'] = db_uri
    flask_app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
    
    # Register Blueprints
    flask_app.register_blueprint(auth_bp)
    flask_app.register_blueprint(player_bp)
    flask_app.register_blueprint(gm_bp)

    # Initialize extensions
    db.init_app(flask_app)
    login_manager.init_app(flask_app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'error'
    login_manager.session_protection = "strong"
    socketio.init_app(flask_app)
    
    # Initialize limiter with app
    limiter.init_app(flask_app)
    # Disable limiter if in testing mode
    if flask_app.config.get('TESTING') or flask_app.testing:
        limiter.enabled = False
    else:
        # Extra safety for tests that might not set TESTING but are clearly tests
        import sys
        if 'pytest' in sys.modules:
            limiter.enabled = False
    
    setup_logging(flask_app)

    @flask_app.context_processor
    def inject_session_state():
        from app.models import GameSession
        session_record = GameSession.query.first()
        state = session_record.state if session_record else 'unknown'
        return dict(session_state=state)

    @flask_app.before_request
    def log_request_info():
        request.start_time = time.time()
        user_id = current_user.id if current_user.is_authenticated else 'anonymous'
        flask_app.logger.info(f'Request: {request.method} {request.path} (User: {user_id})')

    @flask_app.after_request
    def log_response_info(response):
        duration = time.time() - getattr(request, 'start_time', time.time())
        flask_app.logger.info(f'Response: {response.status_code} ({duration:.2f}s)')
        return response

    with flask_app.app_context():
        # Use a local import to ensure socketio is available
        from app.events import connection, battle
        print("Registered SocketIO events:", socketio.server.handlers.keys())
        
        # Only reset if tables exist (avoids errors during first-time setup or tests)
        try:
            from sqlalchemy import inspect
            inspector = inspect(db.engine)
            if inspector.has_table("character") and inspector.has_table("game_session"):
                reset_game_state(flask_app)
        except Exception:
            # If engine is not yet configured or other issues, skip reset
            pass

    @flask_app.route('/')
    def home():
        if current_user.is_authenticated:
            if current_user.role == 'gm':
                return redirect(url_for('gm.dashboard'))
            elif current_user.role == 'player':
                from flask import session
                if session.get('selected_character'):
                    return redirect(url_for('player.lobby'))
                else:
                    return redirect(url_for('player.characters'))
        return redirect(url_for('auth.login'))

    # Global error handlers
    @flask_app.errorhandler(404)
    def page_not_found(e):
        return render_template('error.html', error_code=404, error_message="Page not found."), 404

    @flask_app.errorhandler(403)
    def forbidden(e):
        from flask import flash, redirect, url_for, session
        from flask_login import current_user
        flash("You don't have permission to access this resource.", "error")
        if current_user.is_authenticated:
            if current_user.role == 'player':
                if session.get('selected_character'):
                    return redirect(url_for('player.lobby'))
                else:
                    return redirect(url_for('player.characters'))
            elif current_user.role == 'gm':
                return redirect(url_for('gm.dashboard'))
        return redirect(url_for('auth.login'))

    @flask_app.errorhandler(429)
    def ratelimit_handler(e):
        return render_template('error.html', error_code=429, error_message="Too many requests. Please slow down and try again in a minute."), 429

    @flask_app.errorhandler(Exception)
    def handle_exception(e):
        """Global exception handler for all unhandled errors, including SQLAlchemy errors."""
        # Log the error with traceback for debugging
        flask_app.logger.error(f"Unhandled Exception: {str(e)}", exc_info=True)
        
        # If it's a database error, we should rollback to prevent session corruption
        from sqlalchemy.exc import SQLAlchemyError
        if isinstance(e, SQLAlchemyError):
            db.session.rollback()
            return render_template('error.html', error_code=500, error_message="A database error occurred. Please try again."), 500
            
        # For HTTP errors (like 404, 403, etc. that might be raised as exceptions)
        from werkzeug.exceptions import HTTPException
        if isinstance(e, HTTPException):
            return render_template('error.html', error_code=e.code, error_message=e.description), e.code

        # Default 500 error
        return render_template('error.html', error_code=500, error_message="An unexpected internal server error occurred."), 500

    @socketio.on('heartbeat')
    def handle_heartbeat():
        if current_user.is_authenticated and current_user.role == 'gm':
            from app.models import GameSession
            from datetime import datetime
            game_session = GameSession.query.first()
            if game_session:
                game_session.last_gm_activity = datetime.utcnow()
                db.session.commit()

    # Initialize background task for session lifecycle
    from app.tasks import check_session_lifecycle
    def run_lifecycle_check():
        while True:
            # Check more frequently (every 30s) to match heartbeat
            socketio.sleep(30) 
            try:
                check_session_lifecycle(flask_app)
            except Exception as e:
                flask_app.logger.error(f"Error in lifecycle check: {e}")
    
    socketio.start_background_task(run_lifecycle_check)

    @flask_app.route('/logout')
    def logout_redirect():
        # Helper route for client-side logout on connection loss
        return redirect(url_for('auth.logout'))

    return flask_app

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

if __name__ == '__main__':
    flask_app = create_app()
    socketio.run(flask_app, debug=True)
