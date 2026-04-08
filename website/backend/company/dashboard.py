from flask import render_template, session, redirect, url_for
from database import call_procedure, call_procedure_list
from website.backend.company import company_bp

# Import trực tiếp hàm lấy sinh viên mới từ file student.py
from website.backend.company.student import _get_company_approved_students

@company_bp.route('/')
@company_bp.route('/dashboard')
def dashboard():
    if 'user_id' not in session or session.get('user_type') != 'company':
        return redirect(url_for('auth.login'))

    company_id = session['user_id']

    company_info = call_procedure('sp_Company_GetProfile', [company_id])
    if company_info:
        session['user'] = company_info

    notifications = call_procedure_list('sp_GetNotifications', ['company', 5])
    positions = call_procedure_list('sp_Company_GetPositions', [company_id])
    reports = call_procedure_list('sp_Company_GetReports', [company_id])
    
    # SỬ DỤNG HÀM MỚI THAY VÌ GỌI PROCEDURE CŨ
    students = _get_company_approved_students(company_id)

    data = {
        'user': session.get('user'),
        'company_name': session.get('user_name', session.get('user', {}).get('company_name', 'Doanh nghiệp')),
        'total_positions': len(positions) if positions else 0,
        'total_students': len(students) if students else 0,
        'total_reports': len(reports) if reports else 0,
        'notifications': notifications,
        'notification_count': len(notifications) if notifications else 0
    }
    return render_template('company/dashboard.html', **data)