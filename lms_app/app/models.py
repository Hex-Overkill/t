from .extensions import db
from flask_login import UserMixin
from datetime import datetime
import uuid

# ------------------ USER ------------------
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    profile_pic = db.Column(db.String(500))
    is_admin = db.Column(db.Boolean, default=False)

    # Relationships
    licenses = db.relationship("License", back_populates="user", lazy=True, cascade="all, delete-orphan")
    likes = db.relationship("Like", back_populates="user", lazy=True, cascade="all, delete-orphan")
    comments = db.relationship("Comment", back_populates="user", lazy=True, cascade="all, delete-orphan")
    progress = db.relationship("Progress", back_populates="user", lazy=True, cascade="all, delete-orphan")


# ------------------ LICENSE ------------------
class License(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)
    code = db.Column(db.String(100), default=lambda: str(uuid.uuid4()))
    active = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    user = db.relationship("User", back_populates="licenses")
    course = db.relationship("Course", back_populates="licenses")


# ------------------ COURSE ------------------
class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    is_paid = db.Column(db.Boolean, default=False)
    price = db.Column(db.Float, default=0.0)
    thumbnail = db.Column(db.String(500))
    video = db.Column(db.String(500))  # optional main video

    # Relationships
    chapters = db.relationship("Chapter", back_populates="course", lazy=True, cascade="all, delete-orphan")
    lessons = db.relationship("Lesson", back_populates="course", lazy=True, cascade="all, delete-orphan")
    tools = db.relationship("Tool", back_populates="course", lazy=True, cascade="all, delete-orphan")
    likes = db.relationship("Like", back_populates="course", lazy=True, cascade="all, delete-orphan")
    comments = db.relationship("Comment", back_populates="course", lazy=True, cascade="all, delete-orphan")
    licenses = db.relationship("License", back_populates="course", lazy=True, cascade="all, delete-orphan")
    videos = db.relationship('Video', back_populates='course', lazy=True, cascade='all, delete-orphan')


# ------------------ CHAPTER ------------------
class Chapter(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'))

    # Relationships
    course = db.relationship("Course", back_populates="chapters")
    lessons = db.relationship("Lesson", back_populates="chapter", lazy=True, cascade="all, delete-orphan")


# ------------------ LESSON ------------------
class Lesson(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    video = db.Column(db.Text)
    order = db.Column(db.Integer, default=0)

    chapter_id = db.Column(db.Integer, db.ForeignKey('chapter.id'))
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'))

    chapter = db.relationship("Chapter", back_populates="lessons")
    course = db.relationship("Course", back_populates="lessons")

    # Relationship for user progress (this fixes the dashboard error)
    progress = db.relationship(
        "Progress",
        back_populates="lesson",
        lazy=True,
        cascade="all, delete-orphan"
    )


# ------------------ USER PROGRESS ------------------
class Progress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)
    lesson_id = db.Column(db.Integer, db.ForeignKey('lesson.id'), nullable=True)
    timestamp = db.Column(db.Float, default=0)
    completed = db.Column(db.Boolean, default=False)

    # Relationships
    user = db.relationship("User", back_populates="progress")
    lesson = db.relationship("Lesson", back_populates="progress")
    course = db.relationship("Course")  # optional, if you want to track per course


# ------------------ LIKE ------------------
class Like(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'))

    user = db.relationship("User", back_populates="likes")
    course = db.relationship("Course", back_populates="likes")


# ------------------ COMMENT ------------------
class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'))
    text = db.Column(db.Text, nullable=False)
    parent_id = db.Column(db.Integer, db.ForeignKey('comment.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship("User", back_populates="comments")
    course = db.relationship("Course", back_populates="comments")
    replies = db.relationship(
        "Comment",
        backref=db.backref('parent', remote_side=[id]),
        lazy='dynamic',
        cascade="all, delete-orphan"
    )


# ------------------ TOOLS ------------------
class Tool(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    link = db.Column(db.String(300), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    course = db.relationship("Course", back_populates="tools")


# ------------------ CLASSROOM POSTS ------------------
class ClassroomPost(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# ------------------ VIDEO ------------------
class Video(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(200), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)

    course = db.relationship('Course', back_populates='videos')
