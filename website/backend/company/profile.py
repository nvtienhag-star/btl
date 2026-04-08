from flask import render_template, session, redirect, url_for
from database import call_procedure, call_procedure_list
from website.backend.company import company_bp

@company_bp.route('/profile')
def profile():
    if 'user_id' not in session or session.get('user_type') != 'company':
        return redirect(url_for('auth.login'))
    
    company_id = session['user_id']
    company_info = call_procedure('sp_Company_GetProfile', [company_id])
    
    data = {
        'user': company_info,
        'company': company_info,
        'company_name': session.get('user_name', session.get('user', {}).get('company_name', 'Doanh nghiệp')),
        'notifications': call_procedure_list('sp_GetNotifications', ['company', 5]),
        'notification_count': len(call_procedure_list('sp_GetNotifications', ['company', 5])) if call_procedure_list('sp_GetNotifications', ['company', 5]) else 0
    }
    return render_template('company/profile.html', **data)