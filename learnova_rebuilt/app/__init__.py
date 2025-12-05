import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

db = SQLAlchemy()
login_manager = LoginManager()
bcrypt = Bcrypt()

def create_app():
    app = Flask(__name__, instance_relative_config=True)

    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'devsecret')

    # === FIXED DATABASE PATH ===
    db_path = os.path.join(app.root_path, 'instance', 'learnova.db')
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + db_path

    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static', 'uploads')
    app.config['PROFILE_FOLDER'] = os.path.join(app.root_path, 'static', 'uploads', 'profile')
    app.config['VIDEO_FOLDER'] = os.path.join(app.root_path, 'static', 'uploads', 'videos')

    app.config['WHATSAPP_NUMBER'] = os.getenv('WHATSAPP_NUMBER', '23232159245')
    app.config['FACEBOOK_LINK'] = os.getenv('FACEBOOK_LINK', '')
    app.config['ANDROID_APP_LINK'] = os.getenv('ANDROID_APP_LINK', '')

    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config['PROFILE_FOLDER'], exist_ok=True)
    os.makedirs(app.config['VIDEO_FOLDER'], exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    login_manager.login_view = 'auth.login'

    from .auth import auth_bp
    from .admin import admin_bp
    from .user import user_bp
    from .course import course_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(user_bp, url_prefix='/user')
    app.register_blueprint(course_bp, url_prefix='/course')

    with app.app_context():
        from . import models
        db.create_all()

    return app
