from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_socketio import SocketIO
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import logging
from logging.handlers import RotatingFileHandler
import os

db = SQLAlchemy()
login_manager = LoginManager()
socketio = SocketIO(cors_allowed_origins="*", manage_session=False)
limiter = Limiter(key_func=get_remote_address)

# Configure Logging
def setup_logging(app):
    if not os.path.exists('instance'):
        os.makedirs('instance')
    
    # Policy: INFO-level logs rotate at 10MB, keeping 5 backups.
    # Unauthorized access attempts are prefixed with SECURITY.
    file_handler = RotatingFileHandler(
        'instance/app.log', maxBytes=10*1024*1024, backupCount=5
    )
    file_handler.setFormatter(logging.Formatter(
        '[%(asctime)s] %(levelname)s in %(module)s: %(message)s'
    ))
    file_handler.setLevel(logging.INFO)
    
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)
    app.logger.info('TTRPG Logging Initialized')
