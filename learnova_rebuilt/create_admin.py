from app import create_app, db
from app.models import User
import getpass

app = create_app()
with app.app_context():
    print("Create an admin account (leave username empty to skip).")
    username = input("admin username [admin]: ") or "admin"
    password = getpass.getpass("admin password [admin123]: ") or "admin123"
    email = input("admin email [admin@example.com]: ") or "admin@example.com"
    if User.query.filter_by(username=username).first():
        print("Admin already exists. Skipping creation.")
    else:
        u = User(username=username, email=email, is_admin=True)
        u.set_password(password)
        db.session.add(u); db.session.commit()
        print(f"Admin created: {username} / {password}")
