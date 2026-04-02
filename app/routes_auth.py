from flask import Blueprint, render_template, request, redirect, url_for, abort, flash, session, current_app
from flask_login import login_user, logout_user, current_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError

from app.extensions import db, socketio, limiter
from app.models import User, GameSession, PlacedCreature

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
@limiter.limit("20/minute")
def register():
    if request.method == 'POST':
        print("Form data received:", dict(request.form))
        username = request.form.get('username')
        password = request.form.get('password')
        if not username or not password:
            flash("All fields are required", "error")
            return render_template('register.html')
        if len(password) < 4:
            flash("Password must be at least 4 characters long", "error")
            return render_template('register.html')
        password_hash = generate_password_hash(password)
        user = User(username=username, password_hash=password_hash, role='player')
        try:
            db.session.add(user)
            db.session.commit()
            current_app.logger.info(f"User registered: {username} (ID: {user.id})")
            socketio.emit('player_registered', {'username': username})
            flash(f"User {username} has been created! Please wait for approval.", "success")
            return redirect(url_for('auth.login'))
        except IntegrityError:
            db.session.rollback()
            flash("Username already exists", "error")
            return render_template('register.html')
    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
@limiter.limit("20/minute")
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            if user.role == 'player' and user.approved == True:
                login_user(user)
                current_app.logger.info(f"User logged in: {username} (Role: player)")
                return redirect(url_for('player.characters'))
            elif user.role == 'gm':
                # Check if ANY session exists, not just 'waiting'
                active_session = GameSession.query.first()
                from datetime import datetime
                if active_session is None:
                    game_session = GameSession(state='waiting', last_gm_activity=datetime.utcnow())
                    db.session.add(game_session)
                    db.session.commit()
                    current_app.logger.info("New game session created by GM")
                else:
                    active_session.last_gm_activity = datetime.utcnow()
                    db.session.commit()
                login_user(user)
                current_app.logger.info(f"User logged in: {username} (Role: gm)")
                return redirect(url_for('gm.dashboard'))
            elif user.role == 'player' and user.approved == False:
                session['pending_user_id'] = user.id
                current_app.logger.info(f"User login pending approval: {username}")
                return redirect(url_for('auth.awaiting_approval'))
        else:
            current_app.logger.warning(f"Failed login attempt for username: {username}")
            flash("Invalid username or password", "error")
            return render_template('login.html')
    return render_template('login.html')

@auth_bp.route('/awaiting_approval')
def awaiting_approval():
    user_id = session.get('pending_user_id')
    if not user_id:
        return redirect(url_for('auth.login'))
    
    user = User.query.get(user_id)
    if not user:
        return redirect(url_for('auth.login'))
    
    if user.approved:
        login_user(user)
        flash("Your account has been approved!", "success")
        return redirect(url_for('player.characters'))
        
    return render_template('awaiting_approval.html', user_id=user_id)

@auth_bp.route('/logout')
@login_required
def logout():
    if current_user.role == 'gm':
        game_session = GameSession.query.first()
        current_app.logger.info(f"GM {current_user.username} logging out. Session destroyed.")
        if game_session:
            # Explicit logout destroys the session immediately (Story A4)
            # 1. Notify players FIRST while session still exists in DB for context
            socketio.emit('session_destroyed')
            
            # 2. Purge all placed creatures
            from app.models import PlacedCreature
            PlacedCreature.query.filter_by(game_session_id=game_session.id).delete()
            
            # 3. Delete the session itself
            db.session.delete(game_session)
            db.session.commit()
            
    logout_user()
    return redirect(url_for('auth.login'))

@auth_bp.route('/approve/<int:user_id>', methods=['POST'])
@login_required
def approve_user(user_id):
    if current_user.role != 'gm':
        abort(403) #
    pending_user = User.query.get(user_id)
    if pending_user:
        pending_user.approved = True
        db.session.commit()
        # Notify the specific user's room for automatic redirect
        socketio.emit('account_approved', {'user_id': user_id}, room=f"user_{user_id}")
        # Notify GM dashboard for UI update
        socketio.emit('player_approved', {'user_id': user_id, 'username': pending_user.username})
    return redirect(url_for('gm.dashboard'))

@auth_bp.route('/reject/<int:user_id>', methods=['POST'])
@login_required
def reject_user(user_id):
    if current_user.role != 'gm':
        abort(403) #
    pending_user = User.query.get(user_id)
    if pending_user:
        user_id = pending_user.id
        db.session.delete(pending_user)
        db.session.commit()
        socketio.emit('player_rejected', {'user_id': user_id})
    return redirect(url_for('gm.dashboard'))
