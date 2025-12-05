import os, uuid
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from werkzeug.utils import secure_filename
from flask_login import login_user, logout_user, login_required, current_user
from . import db
from .models import User

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/')
def root():
    return redirect(url_for('auth.login'))

@auth_bp.route('/signup', methods=['GET','POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username','').strip()
        password = request.form.get('password','')
        email = request.form.get('email','').strip() or None
        profile = request.files.get('profile_pic')

        if not username or not password:
            flash('Username & password required','error')
            return redirect(url_for('auth.signup'))

        if User.query.filter_by(username=username).first():
            flash('Username taken','error'); return redirect(url_for('auth.signup'))

        u = User(username=username, email=email)
        u.set_password(password)

        if profile and profile.filename:
            fn = secure_filename(profile.filename)
            save_dir = os.path.join(current_app.config['PROFILE_FOLDER'])
            os.makedirs(save_dir, exist_ok=True)
            profile.save(os.path.join(save_dir, fn))
            u.profile_pic = fn

        db.session.add(u); db.session.commit()
        login_user(u)
        flash('Welcome! Account created.','success')
        return redirect(url_for('user.dashboard'))

    return render_template('auth/signup.html')

@auth_bp.route('/login', methods=['GET','POST'])
def login():
    if request.method=='POST':
        identifier = request.form.get('identifier','').strip()
        password = request.form.get('password','')
        user = User.query.filter((User.username==identifier)|(User.email==identifier)).first()
        if not user or not user.check_password(password):
            flash('Invalid credentials','error'); return redirect(url_for('auth.login'))
        login_user(user)
        if user.is_admin:
            return redirect(url_for('admin.dashboard'))
        return redirect(url_for('user.dashboard'))
    return render_template('auth/login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))
