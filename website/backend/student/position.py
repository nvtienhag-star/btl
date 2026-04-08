# website/backend/student/position.py
from flask import render_template, session, redirect, url_for, flash
from database import call_procedure, call_procedure_list
from website.backend.student import student_bp

# =====================================================
# ROUTE CHO VỊ TRÍ
# =====================================================

@student_bp.route('/positions/<period_id>')
def positions(period_id):
    """Trang danh sách vị trí theo đợt"""
    if 'user' not in session or session.get('user_type') != 'student':
        flash('Vui lòng đăng nhập với tài khoản sinh viên!', 'warning')
        return redirect(url_for('auth.login'))  # ĐÃ SỬA
    
    positions = call_procedure_list('sp_Student_GetPositionsByPeriod', [period_id])
    
    notifications = call_procedure_list('sp_GetNotifications', ['student', 5])
    notification_count = len(notifications) if notifications else 0
    
    data = {
        'user': session['user'],
        'period_id': period_id,
        'positions': positions,
        'notifications': notifications,
        'notification_count': notification_count
    }
    
    return render_template('student/positions.html', **data)


@student_bp.route('/position/<position_id>')
def position_detail(position_id):
    """Trang chi tiết vị trí"""
    if 'user' not in session or session.get('user_type') != 'student':
        flash('Vui lòng đăng nhập với tài khoản sinh viên!', 'warning')
        return redirect(url_for('auth.login'))  # ĐÃ SỬA
    
    position = call_procedure('sp_Student_GetPositionDetail', [position_id])
    
    notifications = call_procedure_list('sp_GetNotifications', ['student', 5])
    notification_count = len(notifications) if notifications else 0
    
    data = {
        'user': session['user'],
        'position_id': position_id,
        'position': position,
        'notifications': notifications,
        'notification_count': notification_count
    }
    
    return render_template('student/position_detail.html', **data)