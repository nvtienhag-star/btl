# website/backend/student/dashboard.py
from flask import render_template, session, redirect, url_for, flash
from functools import wraps
from database import call_procedure, call_procedure_list
from website.backend.student import student_bp  # Import tuyệt đối


def student_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session or session.get('user_type') != 'student':
            flash('Vui lòng đăng nhập với tài khoản sinh viên!', 'warning')
            return redirect(url_for('auth.login'))  # ĐÃ SỬA
        return f(*args, **kwargs)
    return decorated_function


@student_bp.route('/dashboard')
@student_required
def dashboard():
    student_id = session['user_id']
    
    # Lấy thông tin sinh viên
    student_info = call_procedure('sp_Student_GetProfile', [student_id])
    if student_info:
        session['user'] = student_info
    
    # Lấy danh sách đợt thực tập đang mở
    active_periods = call_procedure_list('sp_Student_GetActivePeriods')
    active_periods_count = len(active_periods) if active_periods else 0
    
    # Lấy trạng thái đăng ký
    registrations = call_procedure_list('sp_Student_GetRegistrationStatus', [student_id])
    
    registration_status = 'Chưa đăng ký'
    if registrations and len(registrations) > 0:
        reg = registrations[0]
        if reg.get('status') == 'approved':
            registration_status = 'approved'
        elif reg.get('status') == 'pending':
            registration_status = 'pending'
        elif reg.get('status') == 'rejected':
            registration_status = 'rejected'
    
    # Lấy danh sách báo cáo
    reports = call_procedure_list('sp_Student_GetReports', [student_id])
    pending_reports = 0
    if reports:
        pending_reports = sum(1 for r in reports if r.get('status') == 'submitted')
    
    # Lấy vị trí gợi ý
    suggested_positions = []
    if active_periods and len(active_periods) > 0:
        period_id = active_periods[0].get('period_id')
        if period_id:
            positions = call_procedure_list('sp_Student_GetPositionsByPeriod', [period_id])
            suggested_positions = positions[:3] if positions else []
    
    # Lấy thông báo
    notifications = call_procedure_list('sp_GetNotifications', ['student', 5])
    notification_count = len(notifications) if notifications else 0
    
    # Tính số vị trí còn nhận
    available_positions = 0
    if suggested_positions:
        available_positions = sum(p.get('slots_left', 0) for p in suggested_positions)
    
    data = {
        'user': session['user'],
        'active_periods': active_periods_count,
        'available_positions': available_positions,
        'registration_status': registration_status,
        'pending_reports': pending_reports,
        'suggested_positions': suggested_positions,
        'notifications': notifications,
        'notification_count': notification_count
    }
    
    return render_template('student/dashboard.html', **data)