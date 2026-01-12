from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
from app.utils.cloudinary import upload_file
from ..extensions import db
from ..models import User

ALLOWED_IMAGES = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_IMAGES

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            login_user(user)

            # Redirect based on role
            if user.is_admin:
                return redirect(url_for('admin.dashboard'))   # admin dashboard
            else:
                return redirect(url_for('user.dashboard'))    # normal user dashboard

        flash('Invalid credentials', 'danger')

    return render_template('auth/login.html')


@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')

        profile_pic_file = request.files.get('profile_pic')
        profile_pic_url = None

        if profile_pic_file and allowed_file(profile_pic_file.filename):
            # Upload to Cloudinary
            profile_pic_url = upload_file(profile_pic_file, folder="users/profile_pics")

        # Create user
        user = User(
            username=username,
            email=email,
            password=generate_password_hash(password),
            profile_pic=profile_pic_url
        )
        db.session.add(user)
        db.session.commit()
        flash('Account created successfully!', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/signup.html')

@auth_bp.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('auth.login'))
