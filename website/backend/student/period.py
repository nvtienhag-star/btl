# website/backend/student/period.py
from flask import render_template, session, redirect, url_for, flash
from database import call_procedure_list
from website.backend.student import student_bp


# =====================================================
# ROUTE CHO ĐỢT THỰC TẬP
# =====================================================

@student_bp.route('/periods')
def periods():
    """Trang danh sách đợt thực tập"""
    if 'user' not in session or session.get('user_type') != 'student':
        flash('Vui lòng đăng nhập với tài khoản sinh viên!', 'warning')
        return redirect(url_for('auth.login'))  # ĐÃ SỬA
    
    periods = call_procedure_list('sp_Student_GetAllPeriods')
    
    notifications = call_procedure_list('sp_GetNotifications', ['student', 5])
    notification_count = len(notifications) if notifications else 0
    
    data = {
        'user': session['user'],
        'periods': periods,
        'notifications': notifications,
        'notification_count': notification_count
    }
    
    return render_template('student/periods.html', **data)