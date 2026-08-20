from app import create_app
from models.user import User

app = create_app()

with app.app_context():
    admin = User.query.filter_by(username='admin').first()
    if admin:
        print(f"Admin found. Password hash: {admin.password_hash}")
        print(f"Check password 'admin123': {admin.check_password('admin123')}")
    else:
        print("Admin user not found in DB.")
