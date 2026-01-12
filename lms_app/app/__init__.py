from flask import Flask
from .extensions import db, login_manager
from dotenv import load_dotenv
from .models import User
import cloudinary
import os

load_dotenv()  # <-- loads .env variables

print(os.getenv("CLOUDINARY_API_KEY"))  # for testin

def create_app():
    app = Flask(__name__)

    # ==============================
    # BASIC CONFIG
    # ==============================
    app.config['SECRET_KEY'] = os.getenv("SECRET_KEY", "change-this-secret")
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///lms.db'
    app.config['UPLOAD_FOLDER'] = 'app/static/uploads'

    # ==============================
    # CLOUDINARY CONFIG (🔥 REQUIRED)
    # ==============================
    cloudinary.config(
        cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
        api_key=os.getenv("CLOUDINARY_API_KEY"),
        api_secret=os.getenv("CLOUDINARY_API_SECRET"),
        secure=True
    )

    # ==============================
    # INIT EXTENSIONS
    # ==============================
    db.init_app(app)
    login_manager.init_app(app)

    # ==============================
    # BLUEPRINTS
    # ==============================
    from .auth.routes import auth_bp
    from .main.routes import main_bp
    from .user.routes import user_bp
    from .admin.routes import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(admin_bp)

    # ==============================
    # DB + AUTO ADMIN
    # ==============================
    with app.app_context():
        db.create_all()

        admin_email = "mambubayoh3@gmail.com"
        admin = User.query.filter_by(email=admin_email).first()

        if not admin:
            from werkzeug.security import generate_password_hash

            admin = User(
                username="admin",
                email=admin_email,
                password=generate_password_hash("31210151@PHx"),
                is_admin=True
            )
            db.session.add(admin)
            db.session.commit()
            print("✅ Admin user created automatically")
        else:
            print("ℹ️ Admin user already exists.")

    return app


# ==============================
# FLASK-LOGIN USER LOADER
# ==============================
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
