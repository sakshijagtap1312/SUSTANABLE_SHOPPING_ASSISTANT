from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from models.product import User
from app import db

user_bp = Blueprint('user', __name__)

@user_bp.route('/profile')
@login_required
def profile():
    """User profile page"""
    return render_template('profile.html', user=current_user)

@user_bp.route('/profile/update', methods=['POST'])
@login_required
def update_profile():
    """Update user profile"""
    username = request.form.get('username')
    email = request.form.get('email')
    
    # Check if username/email already taken (by other users)
    existing_user = User.query.filter(User.username == username, User.id != current_user.id).first()
    if existing_user:
        flash('Username already taken', 'error')
        return redirect(url_for('user.profile'))
    
    existing_email = User.query.filter(User.email == email, User.id != current_user.id).first()
    if existing_email:
        flash('Email already registered', 'error')
        return redirect(url_for('user.profile'))
    
    current_user.username = username
    current_user.email = email
    
    db.session.commit()
    flash('Profile updated successfully!', 'success')
    return redirect(url_for('user.profile'))

@user_bp.route('/dashboard')
@login_required
def dashboard():
    """User dashboard with sustainability insights"""
    # Calculate user's sustainability impact
    # This would integrate with your existing analytics logic
    return render_template('dashboard.html', user=current_user)

@user_bp.route('/analytics')
@login_required
def analytics():
    """Detailed sustainability analytics"""
    return render_template('analytics.html')

# CHANGE PROJECT NAME: Link your existing user management routes here
# Add your previous user profile and analytics logic