import os, uuid
from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from . import db
from .models import User, Course, CourseVideo, Enrollment, Notification

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Admin access required','error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return wrapper

def stats():
    return {
        'total_users': User.query.count(),
        'total_courses': Course.query.count(),
        'total_enrollments': Enrollment.query.count()
    }

@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    recent_courses = Course.query.order_by(Course.id.desc()).limit(5).all()
    return render_template('admin/dashboard.html', stats=stats(), recent_courses=recent_courses)

# Users management
@admin_bp.route('/users')
@login_required
@admin_required
def users():
    users = User.query.order_by(User.id.desc()).all()
    return render_template('admin/users.html', users=users, stats=stats())

@admin_bp.route('/users/create', methods=['GET','POST'])
@login_required
@admin_required
def create_user():
    if request.method=='POST':
        username = request.form.get('username').strip()
        password = request.form.get('password')
        email = request.form.get('email') or None
        is_admin = request.form.get('is_admin') == 'on'
        u = User(username=username, email=email, is_admin=is_admin)
        u.set_password(password)
        db.session.add(u); db.session.commit()
        flash('User created','success'); return redirect(url_for('admin.users'))
    return render_template('admin/create_user.html', stats=stats())

@admin_bp.route('/users/<int:uid>/delete', methods=['POST'])
@login_required
@admin_required
def delete_user(uid):
    u = User.query.get_or_404(uid)
    if u.is_admin:
        flash('Cannot delete admin','error'); return redirect(url_for('admin.users'))
    db.session.delete(u); db.session.commit()
    flash('User deleted','success'); return redirect(url_for('admin.users'))

# Courses CRUD
@admin_bp.route('/courses')
@login_required
@admin_required
def courses():
    courses = Course.query.order_by(Course.id.desc()).all()
    return render_template('admin/courses.html', courses=courses, stats=stats())

@admin_bp.route('/courses/create', methods=['GET','POST'])
@login_required
@admin_required
def create_course():
    if request.method=='POST':
        title = request.form.get('title','').strip()
        description = request.form.get('description','').strip()
        thumbnail = request.files.get('thumbnail')
        c = Course(title=title, description=description)
        if thumbnail and thumbnail.filename:
            fn = str(uuid.uuid4()) + os.path.splitext(secure_filename(thumbnail.filename))[1]
            save_dir = current_app.config['VIDEO_FOLDER']  # reuse uploads folder
            thumbnail.save(os.path.join(save_dir, fn))
            c.thumbnail = '/static/uploads/videos/' + fn
        db.session.add(c); db.session.flush()
        # handle videos: uploaded files
        files = request.files.getlist('videos')
        for f in files:
            if f and f.filename:
                vfn = str(uuid.uuid4()) + os.path.splitext(secure_filename(f.filename))[1]
                vdir = current_app.config['VIDEO_FOLDER']
                os.makedirs(vdir, exist_ok=True)
                f.save(os.path.join(vdir, vfn))
                db.session.add(CourseVideo(course_id=c.id, video_url='/static/uploads/videos/' + vfn, title=f.filename))
        # handle video URLs (textarea lines)
        urls = request.form.get('video_urls','').splitlines()
        for u in urls:
            u = u.strip()
            if u:
                db.session.add(CourseVideo(course_id=c.id, video_url=u, title=u))
        db.session.commit()
        flash('Course created','success'); return redirect(url_for('admin.courses'))
    return render_template('admin/course_form.html', stats=stats(), editing=False, course=None)

@admin_bp.route('/courses/<int:cid>/edit', methods=['GET','POST'])
@login_required
@admin_required
def edit_course(cid):
    c = Course.query.get_or_404(cid)
    if request.method=='POST':
        c.title = request.form.get('title','').strip()
        c.description = request.form.get('description','').strip()
        thumbnail = request.files.get('thumbnail')
        if thumbnail and thumbnail.filename:
            fn = str(uuid.uuid4()) + os.path.splitext(secure_filename(thumbnail.filename))[1]
            vdir = current_app.config['VIDEO_FOLDER']
            thumbnail.save(os.path.join(vdir, fn))
            c.thumbnail = '/static/uploads/videos/' + fn
        # add new videos
        files = request.files.getlist('videos')
        for f in files:
            if f and f.filename:
                vfn = str(uuid.uuid4()) + os.path.splitext(secure_filename(f.filename))[1]
                f.save(os.path.join(current_app.config['VIDEO_FOLDER'], vfn))
                db.session.add(CourseVideo(course_id=c.id, video_url='/static/uploads/videos/' + vfn, title=f.filename))
        urls = request.form.get('video_urls','').splitlines()
        for u in urls:
            u = u.strip()
            if u:
                db.session.add(CourseVideo(course_id=c.id, video_url=u, title=u))
        db.session.commit()
        flash('Course updated','success'); return redirect(url_for('admin.courses'))
    return render_template('admin/course_form.html', stats=stats(), editing=True, course=c)

@admin_bp.route('/courses/<int:cid>/delete', methods=['POST'])
@login_required
@admin_required
def delete_course(cid):
    c = Course.query.get_or_404(cid)
    db.session.delete(c); db.session.commit()
    flash('Course deleted','success'); return redirect(url_for('admin.courses'))

@admin_bp.route('/courses/<int:cid>/videos/<int:vid>/delete', methods=['POST'])
@login_required
@admin_required
def delete_video(cid, vid):
    v = CourseVideo.query.get_or_404(vid)
    db.session.delete(v); db.session.commit()
    flash('Video removed','success'); return redirect(url_for('admin.edit_course', cid=cid))

# Enrollments management
@admin_bp.route('/enrollments')
@login_required
@admin_required
def enrollments():
    rows = Enrollment.query.order_by(Enrollment.date_enrolled.desc()).all()
    users = User.query.all()
    courses = Course.query.all()
    return render_template('admin/enrollments.html', enrollments=rows, users=users, courses=courses, stats=stats())

@admin_bp.route('/enrollments/create', methods=['POST'])
@login_required
@admin_required
def enroll_create():
    uid = int(request.form.get('user_id'))
    cid = int(request.form.get('course_id'))
    if not Enrollment.query.filter_by(user_id=uid, course_id=cid).first():
        e = Enrollment(user_id=uid, course_id=cid)
        db.session.add(e); db.session.commit()
    return redirect(url_for('admin.enrollments'))

# Notifications (send to selected users or all)
@admin_bp.route('/notifications')
@login_required
@admin_required
def notifications():
    notes = Notification.query.order_by(Notification.created_at.desc()).all()
    users = User.query.order_by(User.username).all()
    return render_template('admin/notifications.html', notifications=notes, users=users, stats=stats())

@admin_bp.route('/notifications/create', methods=['POST'])
@login_required
@admin_required
def notifications_create():
    title = request.form.get('title','').strip()
    body = request.form.get('body','').strip()
    user_ids = request.form.getlist('user_ids')
    if not user_ids:
        # send to all: create a notification record with user_id NULL and optionally create copies for each user
        n = Notification(user_id=None, title=title, body=body)
        db.session.add(n)
    else:
        for uid in user_ids:
            n = Notification(user_id=int(uid), title=title, body=body)
            db.session.add(n)
    db.session.commit()
    flash('Notification created','success'); return redirect(url_for('admin.notifications'))
