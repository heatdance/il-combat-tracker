from app.extensions import db
from flask_login import UserMixin

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String, unique=True, nullable=False)
    password_hash = db.Column(db.String, nullable=False)
    role = db.Column(db.String, nullable=False)
    approved = db.Column(db.Boolean, default=False)

class Character(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    user = db.relationship('User', backref='characters')
    name = db.Column(db.String, nullable=False)
    max_hp = db.Column(db.Integer, nullable=False)
    current_hp = db.Column(db.Integer, nullable=False)
    previous_hp = db.Column(db.Integer, nullable=True)
    image_path = db.Column(db.String, nullable=True)
    has_frame = db.Column(db.Boolean, default=True)
    crop_x = db.Column(db.Float, default=0.0)
    crop_y = db.Column(db.Float, default=0.0)
    crop_w = db.Column(db.Float, default=100.0)
    crop_h = db.Column(db.Float, default=100.0)
    turn_finished = db.Column(db.Boolean, default=False)

class Creature(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    max_hp = db.Column(db.Integer, nullable=True)
    current_hp = db.Column(db.Integer, nullable=True)
    previous_hp = db.Column(db.Integer, nullable=True)
    image_path = db.Column(db.String, nullable=True)
    has_frame = db.Column(db.Boolean, default=False)
    crop_x = db.Column(db.Float, default=0.0)
    crop_y = db.Column(db.Float, default=0.0)
    crop_w = db.Column(db.Float, default=100.0)
    crop_h = db.Column(db.Float, default=100.0)

class PlacedCreature(db.Model):
    # Coordinates (x_pos, y_pos) and dimensions (width, height)
    # are stored as percentages of the 16:9 board.
    creature = db.relationship('Creature')
    game_session = db.relationship('GameSession')
    id = db.Column(db.Integer, primary_key=True)
    game_session_id = db.Column(db.Integer, db.ForeignKey('game_session.id'), nullable=False)
    creature_id = db.Column(db.Integer, db.ForeignKey('creature.id'), nullable=False)
    x_pos = db.Column(db.Float, nullable=False)
    y_pos = db.Column(db.Float, nullable=False)
    width = db.Column(db.Float, nullable=False)
    height = db.Column(db.Float, nullable=False)
    z_index = db.Column(db.Integer, nullable=False)
    hp_visible = db.Column(db.Boolean, default=True, nullable=False)
    name_visible = db.Column(db.Boolean, default=True, nullable=False)
    # Instance-specific HP tracking
    current_hp = db.Column(db.Integer, nullable=True)
    max_hp = db.Column(db.Integer, nullable=True)
    previous_hp = db.Column(db.Integer, nullable=True)

class Background(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    image_path = db.Column(db.String, nullable=True)

class GameSession(db.Model):
    # Background transform coordinates (bg_x_pos, bg_y_pos)
    # and dimensions (bg_width, bg_height) are stored as percentages of the 16:9 board.
    id = db.Column(db.Integer, primary_key=True)
    state = db.Column(db.String, default='waiting')
    background_id = db.Column(db.Integer, db.ForeignKey('background.id'), nullable=True)
    active_background = db.relationship('Background')
    bg_x_pos = db.Column(db.Float, default=0.0)
    bg_y_pos = db.Column(db.Float, default=0.0)
    bg_width = db.Column(db.Float, default=100.0)
    bg_height = db.Column(db.Float, default=100.0)
    curtain_dropped = db.Column(db.Boolean, default=False)
    current_round = db.Column(db.Integer, default=1)
    current_side = db.Column(db.String, nullable=True)
    initiative_result = db.Column(db.Integer, nullable=True)
    initiative_winner = db.Column(db.String, nullable=True)
    initiative_roller_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    last_gm_activity = db.Column(db.DateTime, nullable=True)
