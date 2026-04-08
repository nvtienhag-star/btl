from flask import render_template, request, session, redirect, url_for
from database import call_procedure_list
from website.backend.company import company_bp

@company_bp.route('/reports', methods=['GET'])
def reports():
    if 'user_id' not in session or session.get('user_type') != 'company':
        return redirect(url_for('auth.login'))
    
    company_id = session['user_id']
    
    data = {
        'user': session.get('user'),
        'company_name': session.get('user_name', session.get('user', {}).get('company_name', 'Doanh nghiệp')),
        'reports': call_procedure_list('sp_Company_GetReports', [company_id]),
        'notifications': call_procedure_list('sp_GetNotifications', ['company', 5]),
        'notification_count': len(call_procedure_list('sp_GetNotifications', ['company', 5])) if call_procedure_list('sp_GetNotifications', ['company', 5]) else 0
    }
    return render_template('company/reports.html', **data)