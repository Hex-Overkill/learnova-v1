from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from .models import Course, CourseVideo, Enrollment
from . import db
from datetime import datetime

course_bp = Blueprint('course', __name__)

@course_bp.route('/<int:course_id>')
@login_required
def view(course_id):
    c = Course.query.get_or_404(course_id)
    videos = c.videos
    e = Enrollment.query.filter_by(user_id=current_user.id, course_id=course_id).first()
    last_pos = e.last_position if e else 0
    return render_template('course/view.html', course=c, videos=videos, last_pos=last_pos)

@course_bp.route('/<int:course_id>/progress', methods=['POST'])
@login_required
def save_progress(course_id):
    data = request.get_json() or {}
    pos = float(data.get('position', 0.0))
    e = Enrollment.query.filter_by(user_id=current_user.id, course_id=course_id).first()
    if not e:
        e = Enrollment(user_id=current_user.id, course_id=course_id)
        db.session.add(e)
    e.last_position = pos
    e.last_watched_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'ok': True})
