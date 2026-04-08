# website/backend/student/report.py
from flask import render_template, session, redirect, url_for, flash, request, current_app
from database import call_procedure, call_procedure_list
from website.backend.student import student_bp
import os
from werkzeug.utils import secure_filename
import time

# Các định dạng file cho phép
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'txt', 'jpg', 'png'}

def allowed_file(filename):
    """Kiểm tra định dạng file có được phép không"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@student_bp.route('/reports')
def reports():
    """Trang danh sách báo cáo"""
    if 'user' not in session or session.get('user_type') != 'student':
        flash('Vui lòng đăng nhập với tài khoản sinh viên!', 'warning')
        return redirect(url_for('auth.login'))
    
    student_id = session['user_id']
    reports = call_procedure_list('sp_Student_GetReports', [student_id])
    
    # Lấy position_id từ đăng ký đã được duyệt (nếu có)
    registrations = call_procedure_list('sp_Student_GetRegistrationStatus', [student_id])
    approved_position_id = None
    if registrations:
        for reg in registrations:
            if reg.get('status') == 'approved':
                approved_position_id = reg.get('position_id')
                break
    
    notifications = call_procedure_list('sp_GetNotifications', ['student', 5])
    notification_count = len(notifications) if notifications else 0
    
    data = {
        'user': session['user'],
        'reports': reports,
        'approved_position_id': approved_position_id,
        'notifications': notifications,
        'notification_count': notification_count
    }
    
    return render_template('student/reports.html', **data)


@student_bp.route('/submit-report', methods=['POST'])
def submit_report():
    """Xử lý nộp báo cáo (bao gồm upload file)"""
    if 'user' not in session or session.get('user_type') != 'student':
        flash('Vui lòng đăng nhập với tài khoản sinh viên!', 'warning')
        return redirect(url_for('auth.login'))
    
    student_id = session['user_id']
    position_id = request.form.get('position_id')
    report_type = request.form.get('report_type')
    report_week = request.form.get('report_week')
    title = request.form.get('title')
    content = request.form.get('content')
    
    # Xử lý upload file
    file_path = ''
    if 'file' in request.files:
        file = request.files['file']
        if file and file.filename != '' and allowed_file(file.filename):
            # Tạo tên file an toàn và duy nhất
            original_filename = secure_filename(file.filename)
            unique_filename = f"{student_id}_{int(time.time())}_{original_filename}"
            save_path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
            file.save(save_path)
            file_path = f"/static/uploads/{unique_filename}"
            flash(f'Đã tải lên file: {original_filename}', 'info')
    
    # Kiểm tra position_id có tồn tại không
    if not position_id:
        flash('Bạn chưa được duyệt đăng ký thực tập nào!', 'danger')
        return redirect(url_for('student_bp.reports'))
    
    result = call_procedure('sp_Student_SubmitReport', 
                           [student_id, position_id, report_type, report_week, title, content, file_path])
    
    if result and result.get('success'):
        flash(result.get('message'), 'success')
    else:
        flash(result.get('message', 'Nộp báo cáo thất bại!'), 'danger')
    
    return redirect(url_for('student_bp.reports'))