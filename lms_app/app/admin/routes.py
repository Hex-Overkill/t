from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.utils.cloudinary import upload_file
from ..extensions import db
from ..models import (
    Course,
    Tool,
    ClassroomPost,
    Chapter,
    Lesson,
    License,
    User
)
import uuid

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


# -----------------------------
# Admin Guard
# -----------------------------
def admin_required():
    if not current_user.is_admin:
        flash("Access denied!", "danger")
        return False
    return True


# -----------------------------
# Admin Dashboard
# -----------------------------
@admin_bp.route('/')
@login_required
def dashboard():
    if not admin_required():
        return redirect(url_for('main.landing'))

    courses = Course.query.all()
    tools = Tool.query.all()
    posts = ClassroomPost.query.order_by(ClassroomPost.created_at.desc()).all()

    return render_template(
        'admin/dashboard.html',
        courses=courses,
        tools=tools,
        posts=posts
    )


# -----------------------------
# Upload Course (Cloudinary)
# -----------------------------
@admin_bp.route("/upload", methods=["GET", "POST"])
@login_required
def upload_course():
    if not admin_required():
        return redirect(url_for("main.landing"))

    if request.method == "POST":
        title = request.form.get("title")
        description = request.form.get("description")
        is_paid = "is_paid" in request.form
        price = float(request.form.get("price") or 0)

        thumbnail = request.files.get("thumbnail")
        thumb_url = upload_file(thumbnail, "courses/thumbnails") if thumbnail else None

        course = Course(
            title=title,
            description=description,
            is_paid=is_paid,
            price=price,
            thumbnail=thumb_url
        )

        db.session.add(course)
        db.session.commit()

        # Auto-generate licenses for paid courses
        if is_paid:
            user_ids = request.form.getlist("user_ids")
            for uid in user_ids:
                user = User.query.get(int(uid))
                if user:
                    license = License(
                        user_id=user.id,
                        course_id=course.id,
                        code=str(uuid.uuid4()),
                        active=True
                    )
                    db.session.add(license)

            db.session.commit()
            flash("Paid course uploaded and licenses generated!", "success")
        else:
            flash("Course uploaded successfully!", "success")

        return redirect(url_for("admin.dashboard"))

    users = User.query.all()
    return render_template("admin/upload.html", users=users)


# -----------------------------
# Add Chapter
# -----------------------------
@admin_bp.route('/course/<int:course_id>/chapter', methods=['POST'])
@login_required
def add_chapter(course_id):
    if not admin_required():
        return redirect(url_for('main.landing'))

    title = request.form.get("title")
    if not title:
        flash("Chapter title is required.", "danger")
        return redirect(url_for('admin.dashboard'))

    chapter = Chapter(title=title, course_id=course_id)
    db.session.add(chapter)
    db.session.commit()

    flash("Chapter added!", "success")
    return redirect(url_for('admin.dashboard'))


# -----------------------------
# Upload Lesson Video
# -----------------------------
@admin_bp.route('/lesson/upload', methods=['POST'])
@login_required
def upload_lesson():
    if not admin_required():
        return redirect(url_for('main.landing'))

    title = request.form.get("title")
    chapter_id = request.form.get("chapter_id")
    course_id = request.form.get("course_id")
    video = request.files.get("video")

    if not all([title, chapter_id, course_id, video]):
        flash("All lesson fields are required.", "danger")
        return redirect(url_for('admin.dashboard'))

    video_url = upload_file(
        video,
        folder="courses/lessons",
        resource_type="video"
    )

    lesson = Lesson(
        title=title,
        video=video_url,
        chapter_id=chapter_id,
        course_id=course_id
    )

    db.session.add(lesson)
    db.session.commit()

    flash("Lesson uploaded successfully!", "success")
    return redirect(url_for('admin.dashboard'))


# -----------------------------
# Tools Per Course
# -----------------------------
@admin_bp.route('/tools', methods=['GET', 'POST'])
@login_required
def tools():
    if not admin_required():
        return redirect(url_for('main.landing'))

    courses = Course.query.all()

    if request.method == 'POST':
        tool = Tool(
            title=request.form.get('title'),
            link=request.form.get('link'),
            course_id=request.form.get('course_id')
        )
        db.session.add(tool)
        db.session.commit()
        flash("Tool added!", "success")
        return redirect(url_for('admin.dashboard'))

    return render_template('admin/tools.html', courses=courses)


# -----------------------------
# Classroom Posts
# -----------------------------
@admin_bp.route('/classroom', methods=['GET', 'POST'])
@login_required
def classroom():
    if not admin_required():
        return redirect(url_for('main.landing'))

    courses = Course.query.all()

    if request.method == 'POST':
        post = ClassroomPost(
            title=request.form.get('title'),
            content=request.form.get('content'),
            user_id=current_user.id,
            course_id=request.form.get('course_id')
        )
        db.session.add(post)
        db.session.commit()
        flash("Post published!", "success")
        return redirect(url_for('admin.dashboard'))

    return render_template('admin/classroom.html', courses=courses)


# -----------------------------
# Edit Course
# -----------------------------
@admin_bp.route('/edit_course/<int:course_id>', methods=['GET', 'POST'])
@login_required
def edit_course(course_id):
    if not admin_required():
        return redirect(url_for('main.landing'))

    course = Course.query.get_or_404(course_id)

    if request.method == 'POST':
        course.title = request.form.get('title')
        course.description = request.form.get('description')
        course.is_paid = 'is_paid' in request.form
        course.price = float(request.form.get('price') or 0)

        thumbnail = request.files.get('thumbnail')
        if thumbnail and thumbnail.filename:
            course.thumbnail = upload_file(thumbnail, "courses/thumbnails")

        # Reset lessons safely
        Lesson.query.filter_by(course_id=course.id).delete()

        lesson_titles = request.form.getlist("lesson_titles[]")
        lesson_videos = request.files.getlist("lesson_videos[]")

        for index, (title, video) in enumerate(zip(lesson_titles, lesson_videos)):
            if not title:
                continue

            video_url = upload_file(
                video,
                folder="courses/lessons",
                resource_type="video"
            ) if video and video.filename else None

            lesson = Lesson(
                title=title,
                video=video_url,
                course_id=course.id,
                order=index
            )
            db.session.add(lesson)

        db.session.commit()
        flash("Course updated successfully!", "success")
        return redirect(url_for('admin.dashboard'))

    return render_template('admin/edit_course.html', course=course)


# -----------------------------
# License Management
# -----------------------------
@admin_bp.route('/licenses', methods=['GET', 'POST'])
@login_required
def manage_licenses():
    if not admin_required():
        return redirect(url_for('main.landing'))

    courses = Course.query.all()
    users = User.query.all()
    licenses = License.query.all()

    if request.method == 'POST':
        license = License(
            user_id=request.form.get('user_id'),
            course_id=request.form.get('course_id'),
            code=str(uuid.uuid4()),
            active=True
        )
        db.session.add(license)
        db.session.commit()
        flash("License generated successfully!", "success")
        return redirect(url_for('admin.manage_licenses'))

    return render_template(
        'admin/licenses.html',
        courses=courses,
        users=users,
        licenses=licenses
    )


@admin_bp.route("/licenses/toggle/<int:license_id>")
@login_required
def toggle_license(license_id):
    if not admin_required():
        return redirect(url_for("main.landing"))

    license = License.query.get_or_404(license_id)
    license.active = not license.active
    db.session.commit()

    status = "activated" if license.active else "deactivated"
    flash(
        f"License for {license.user.username} on {license.course.title} has been {status}.",
        "success"
    )
    return redirect(url_for("admin.manage_licenses"))
