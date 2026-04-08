from flask import render_template, session, redirect, url_for, flash
from functools import wraps
from database import call_procedure, call_procedure_list
from website.backend.lecturer import lecturer_bp


def lecturer_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session or session.get('user_type') != 'lecturer':
            flash('Vui lòng đăng nhập với tài khoản giảng viên!', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


@lecturer_bp.route('/dashboard')
@lecturer_required
def dashboard():
    lecturer_id = session['user_id']

    lecturer_info = call_procedure('sp_Lecturer_GetProfile', [lecturer_id])
    if lecturer_info:
        session['user'] = lecturer_info

    students = call_procedure_list('sp_Lecturer_GetStudents', [lecturer_id])
    pending_registrations = call_procedure_list('sp_Lecturer_GetPendingRegistrations', [lecturer_id])
    pending_reports = call_procedure_list('sp_Lecturer_GetPendingReports', [lecturer_id])
    notifications = call_procedure_list('sp_GetNotifications', ['lecturer', 5])

    print("DEBUG dashboard lecturer_id =", lecturer_id)
    print("DEBUG dashboard students =", students)
    print("DEBUG dashboard pending_registrations =", pending_registrations)

    approved_students = len(students) if students else 0
    pending_registration_count = len(pending_registrations) if pending_registrations else 0
    pending_report_count = len(pending_reports) if pending_reports else 0
    graded_students = 0

    if students:
        graded_students = sum(1 for s in students if s.get('lecturer_score') is not None)

    data = {
        'user': session.get('user'),
        'students': students[:5] if students else [],
        'pending_registrations': pending_registrations[:5] if pending_registrations else [],
        'pending_reports': pending_reports[:5] if pending_reports else [],
        'approved_students_count': approved_students,
        'pending_registration_count': pending_registration_count,
        'pending_report_count': pending_report_count,
        'graded_students_count': graded_students,
        'notifications': notifications,
        'notification_count': len(notifications) if notifications else 0
    }
    return render_template('lecturer/dashboard.html', **data)
