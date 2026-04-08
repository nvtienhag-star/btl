# website/backend/student/feedback.py
from flask import render_template, session, redirect, url_for, flash
from database import call_procedure_list
from website.backend.student import student_bp


# =====================================================
# ROUTE CHO NHẬN XÉT
# =====================================================

@student_bp.route('/feedbacks')
def feedbacks():
    """Trang nhận xét từ giảng viên và doanh nghiệp"""
    if 'user' not in session or session.get('user_type') != 'student':
        flash('Vui lòng đăng nhập với tài khoản sinh viên!', 'warning')
        return redirect(url_for('auth.login'))  # ĐÃ SỬA
    
    student_id = session['user_id']
    feedbacks = call_procedure_list('sp_Student_GetFeedbacks', [student_id])
    
    notifications = call_procedure_list('sp_GetNotifications', ['student', 5])
    notification_count = len(notifications) if notifications else 0
    
    data = {
        'user': session['user'],
        'feedbacks': feedbacks,
        'notifications': notifications,
        'notification_count': notification_count
    }
    
    return render_template('student/feedbacks.html', **data)