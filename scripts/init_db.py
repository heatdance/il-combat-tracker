import os
import sys

# Add the parent directory to the Python path so we can import from 'app'
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.app import create_app
from app.extensions import db
from app.models import User, Creature, Background, Character
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    # Create all tables
    db.create_all()
    
    # 1. Seed GM User
    if not User.query.filter_by(username='gm').first():
        hashed_pw = generate_password_hash('test')
        gm = User(username='gm', password_hash=hashed_pw, role='gm', approved=True)
        db.session.add(gm)
        print("Default GM user created!")

    # 2. Seed Player Users and Characters
    for i in range(1, 6):
        username = f'user{i}'
        char_name = f'character{i}'
        
        player = User.query.filter_by(username=username).first()
        if not player:
            hashed_pw = generate_password_hash('test')
            player = User(username=username, password_hash=hashed_pw, role='player', approved=True)
            db.session.add(player)
            db.session.commit() # Commit so we have an ID for the character
            print(f"Default Player {username} created!")

        if not Character.query.filter_by(name=char_name).first():
            char = Character(name=char_name, max_hp=10, current_hp=10, user_id=player.id)
            db.session.add(char)
            print(f"Default Player character {char_name} created!")

    # 3. Seed Test Creature
    if not Creature.query.filter_by(name='creature name').first():
        creature = Creature(name='creature name', max_hp=10, current_hp=10, image_path='uploads/pngtree-evil-creature-monster-png-image_11667671.png', has_frame=False)
        db.session.add(creature)
        print("Test Creature seeded!")

    # 4. Seed Test Background
    if not Background.query.filter_by(name='background name').first():
        bg = Background(name='background name', image_path='uploads/ef9ca5c03f53d20b0114d9f5e2337864.gif')
        db.session.add(bg)
        print("Test Background seeded!")

    db.session.commit()
    print("Database initialization complete.")