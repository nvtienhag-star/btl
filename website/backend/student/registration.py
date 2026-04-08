# website/backend/student/registration.py
from flask import render_template, session, redirect, url_for, flash, request
from database import call_procedure, call_procedure_list
from website.backend.student import student_bp


# =====================================================
# ROUTE CHO ĐĂNG KÝ CỦA TÔI
# =====================================================

@student_bp.route('/my-registrations')
def my_registrations():
    """Trang danh sách đăng ký của sinh viên"""
    if 'user' not in session or session.get('user_type') != 'student':
        flash('Vui lòng đăng nhập với tài khoản sinh viên!', 'warning')
        return redirect(url_for('auth.login'))  # ĐÃ SỬA
    
    student_id = session['user_id']
    registrations = call_procedure_list('sp_Student_GetRegistrationStatus', [student_id])
    
    notifications = call_procedure_list('sp_GetNotifications', ['student', 5])
    notification_count = len(notifications) if notifications else 0
    
    data = {
        'user': session['user'],
        'registrations': registrations,
        'notifications': notifications,
        'notification_count': notification_count
    }
    
    return render_template('student/my_registrations.html', **data)


@student_bp.route('/register', methods=['POST'])
def register():
    """Xử lý đăng ký thực tập"""
    if 'user' not in session or session.get('user_type') != 'student':
        flash('Vui lòng đăng nhập với tài khoản sinh viên!', 'warning')
        return redirect(url_for('auth.login'))  # ĐÃ SỬA
    
    student_id = session['user_id']
    position_id = request.form.get('position_id')
    notes = request.form.get('notes', '')
    
    result = call_procedure('sp_Student_Register', [student_id, position_id, notes])
    
    if result and result.get('success'):
        flash(result.get('message'), 'success')
    else:
        flash(result.get('message', 'Đăng ký thất bại!'), 'danger')
    
    return redirect(url_for('student_bp.my_registrations'))


@student_bp.route('/cancel-registration/<int:reg_id>', methods=['POST'])
def cancel_registration(reg_id):
    """Xử lý hủy đăng ký"""
    if 'user' not in session or session.get('user_type') != 'student':
        flash('Vui lòng đăng nhập với tài khoản sinh viên!', 'warning')
        return redirect(url_for('auth.login'))  # ĐÃ SỬA
    
    student_id = session['user_id']
    result = call_procedure('sp_Student_CancelRegistration', [reg_id, student_id])
    
    if result and result.get('success'):
        flash(result.get('message'), 'success')
    else:
        flash(result.get('message', 'Hủy đăng ký thất bại!'), 'danger')
    
    return redirect(url_for('student_bp.my_registrations'))