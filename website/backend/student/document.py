# website/backend/student/document.py
from flask import render_template, session, redirect, url_for, flash
from database import call_procedure_list
from website.backend.student import student_bp


# =====================================================
# ROUTE CHO TÀI LIỆU MẪU
# =====================================================

@student_bp.route('/documents')
def documents():
    """Trang tài liệu mẫu"""
    if 'user' not in session or session.get('user_type') != 'student':
        flash('Vui lòng đăng nhập với tài khoản sinh viên!', 'warning')
        return redirect(url_for('auth.login'))  # ĐÃ SỬA
    
    documents = call_procedure_list('sp_Lecturer_GetDocuments')
    
    notifications = call_procedure_list('sp_GetNotifications', ['student', 5])
    notification_count = len(notifications) if notifications else 0
    
    data = {
        'user': session['user'],
        'documents': documents,
        'notifications': notifications,
        'notification_count': notification_count
    }
    
    return render_template('student/documents.html', **data)