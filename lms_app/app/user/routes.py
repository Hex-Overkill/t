from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from ..models import Course, ClassroomPost, Like, Comment, Tool, db, License, Lesson

user_bp = Blueprint('user', __name__, url_prefix='/user')


# ---------------- DASHBOARD ----------------
@login_required
@user_bp.route('/dashboard')
def dashboard():
    courses = Course.query.all()
    
    # User progress per course (percentage)
    progress_data = {}
    for course in courses:
        lessons = course.lessons
        total = len(lessons)
        if total == 0:
            progress_data[course.id] = 0
            continue
        completed = sum(1 for l in lessons if any(
            p.completed for p in l.progress if p.user_id == current_user.id
        ))
        progress_data[course.id] = int((completed / total) * 100)

    # Licenses for paid courses
    licenses = {lic.course_id: lic.active for lic in current_user.licenses}

    return render_template(
        'user/dashboard.html',
        courses=courses,
        progress=progress_data,
        licenses=licenses
    )


# ---------------- PROFILE ----------------
@user_bp.route('/profile')
@login_required
def profile():
    return render_template('user/profile.html', user=current_user)


# ---------------- VIEW COURSE ----------------
@user_bp.route('/course/<int:course_id>')
@login_required
def view_course(course_id):
    course = Course.query.get_or_404(course_id)
    lessons = Lesson.query.filter_by(course_id=course.id).order_by(Lesson.order.asc()).all()
    tools = Tool.query.filter_by(course_id=course.id).all()

    # Check license for paid courses
    if course.is_paid:
        license = License.query.filter_by(
            user_id=current_user.id,
            course_id=course.id,
            active=True
        ).first()
        if not license:
            flash("You need a license to access this paid course.", "danger")
            return redirect(url_for('main.landing'))

    # Render course page with lessons and tools
    return render_template(
        'user/view_course.html',
        course=course,
        lessons=lessons,
        tools=tools
    )


# ---------------- PURCHASE COURSE ----------------
@user_bp.route('/purchase/<int:course_id>', methods=['POST'])
@login_required
def purchase_course(course_id):
    course = Course.query.get_or_404(course_id)
    if not course.is_paid:
        flash('This course is free, no purchase needed.', 'info')
        return redirect(url_for('user.view_course', course_id=course_id))

    license = License.query.filter_by(user_id=current_user.id, course_id=course_id).first()
    if license:
        license.active = True
    else:
        license = License(user_id=current_user.id, course_id=course_id, active=True)
        db.session.add(license)
    db.session.commit()
    flash('Course purchased successfully!', 'success')
    return redirect(url_for('user.view_course', course_id=course_id))


# ---------------- LIKE COURSE ----------------
@user_bp.route('/course/<int:course_id>/like', methods=['POST'])
@login_required
def like_course(course_id):
    if not Like.query.filter_by(user_id=current_user.id, course_id=course_id).first():
        like = Like(user_id=current_user.id, course_id=course_id)
        db.session.add(like)
        db.session.commit()
    return redirect(url_for('user.view_course', course_id=course_id))


# ---------------- UNLIKE COURSE ----------------
@user_bp.route('/course/<int:course_id>/unlike', methods=['POST'])
@login_required
def unlike_course(course_id):
    like = Like.query.filter_by(user_id=current_user.id, course_id=course_id).first()
    if like:
        db.session.delete(like)
        db.session.commit()
    return redirect(url_for('user.view_course', course_id=course_id))

@user_bp.route('/course/<int:course_id>/verify_license', methods=['POST'])
@login_required
def verify_license(course_id):
    code = request.form.get('license_code')
    license = License.query.filter_by(course_id=course_id, code=code, active=True).first()

    if license and license.user_id == current_user.id:
        flash("License verified! You can now access the course.", "success")
        return redirect(url_for('user.view_course', course_id=course_id))
    else:
        flash("Invalid license code!", "danger")
        return redirect(url_for('user.dashboard'))

@user_bp.route('/submit_license', methods=['POST'])
@login_required
def submit_license():
    course_id = request.form.get('course_id')
    license_code = request.form.get('license_code').strip()

    if not course_id or not license_code:
        flash("Invalid submission.", "danger")
        return redirect(url_for('user.dashboard'))

    # Find the license for this user and course
    license = License.query.filter_by(
        user_id=current_user.id,
        course_id=course_id,
        code=license_code,
        active=True
    ).first()

    if license:
        flash("License accepted! You can now view the course.", "success")
        return redirect(url_for('user.view_course', course_id=course_id))
    else:
        flash("Invalid license code or not assigned to you.", "danger")
        return redirect(url_for('user.dashboard'))