from flask import Blueprint, render_template, current_app, redirect, url_for
from flask_login import login_required, current_user
from .models import Course, Enrollment, Notification
from . import db

user_bp = Blueprint('user', __name__)

@user_bp.route('/')
def index():
    # redirect to dashboard if logged in, else to login
    from flask_login import current_user
    if current_user.is_authenticated:
        return redirect(url_for('user.dashboard'))
    return redirect('/login')

@user_bp.route('/dashboard')
@login_required
def dashboard():
    all_courses = Course.query.order_by(Course.title).all()
    enrolled_ids = {e.course_id for e in current_user.enrollments}
    notifications = Notification.query.filter((Notification.user_id==current_user.id)|(Notification.user_id==None)).order_by(Notification.created_at.desc()).all()
    return render_template('user/dashboard.html', all_courses=all_courses, enrolled_ids=enrolled_ids, notifications=notifications, user=current_user, whatsapp=current_app.config['WHATSAPP_NUMBER'], facebook=current_app.config['FACEBOOK_LINK'], drive_link=current_app.config['ANDROID_APP_LINK'])

@user_bp.route('/enroll/<int:cid>', methods=['POST'])
@login_required
def enroll(cid):
    if not Enrollment.query.filter_by(user_id=current_user.id, course_id=cid).first():
        e = Enrollment(user_id=current_user.id, course_id=cid)
        db.session.add(e); db.session.commit()
    return redirect(url_for('user.dashboard'))

@user_bp.route('/unenroll/<int:cid>', methods=['POST'])
@login_required
def unenroll(cid):
    e = Enrollment.query.filter_by(user_id=current_user.id, course_id=cid).first()
    if e:
        db.session.delete(e); db.session.commit()
    return redirect(url_for('user.dashboard'))

@user_bp.route('/notifications')
@login_required
def view_notifications():
    notes = Notification.query.filter((Notification.user_id==current_user.id)|(Notification.user_id==None)).order_by(Notification.created_at.desc()).all()
    return render_template('user/notifications.html', notifications=notes)

@user_bp.route('/about')
@login_required
def about():
    return render_template('user/about.html', 
        user=current_user,
        whatsapp=current_app.config['WHATSAPP_NUMBER'],
        facebook=current_app.config['FACEBOOK_LINK'],
        drive_link=current_app.config['ANDROID_APP_LINK']
    )
