from flask import Flask, redirect, url_for
from core.extensions import db, login_manager, limiter, bcrypt, csrf
from models.user import User
from models.alert import Alert
from models.activity import Activity
from models.audit_log import AuditLog

from auth.routes import auth_bp
from dashboards.admin import admin_bp
from dashboards.analyst import analyst_bp
from dashboards.user import user_bp

import datetime

def create_app():
    app = Flask(__name__)
    app.config.from_pyfile("config.py")

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    limiter.init_app(app)
    bcrypt.init_app(app)
    csrf.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(analyst_bp, url_prefix="/analyst")
    app.register_blueprint(user_bp, url_prefix="/user")

    @app.route("/")
    def index():
        return redirect(url_for("auth.login"))

    # CLI Command to seed database
    @app.cli.command("seed")
    def seed_db():
        """Seeds the database with users and demo data."""
        with app.app_context():
            db.create_all()

            if User.query.count() == 0:
                admin = User(username="admin", email="admin@soc.local", role="admin")
                admin.set_password("admin123")

                analyst = User(username="analyst", email="analyst@soc.local", role="analyst")
                analyst.set_password("analyst123")

                user1 = User(username="jsmith", email="jsmith@soc.local", role="user", department="Finance", risk_score=0.1)
                user1.set_password("user123")

                user2 = User(username="thacker", email="thacker@soc.local", role="user", department="Engineering", risk_score=0.85, is_locked=True)
                user2.set_password("user123")

                db.session.add_all([admin, analyst, user1, user2])
                db.session.commit()

                # Add some stub alerts
                alert1 = Alert(user_id=user2.id, severity="Critical", explanation="Unusual login hour and massive database download detected.", anomaly_score=0.9, auto_response_taken=True, auto_response_action="Account Locked & Forensic Logging Enabled")
                alert2 = Alert(user_id=user1.id, severity="Medium", explanation="Multiple failed login attempts from unseen IP.", anomaly_score=0.6, auto_response_taken=True, auto_response_action="Alert sent to Admin")
                
                db.session.add_all([alert1, alert2])
                db.session.commit()

                print("✅ Database SEEDED successfully.")
            else:
                print("Database already populated. Skipping seed.")

    return app

if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        db.create_all() # Ensure the db exists when running directly
    app.run(debug=True, port=5001)