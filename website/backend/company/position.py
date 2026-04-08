from flask import render_template, request, session, flash, redirect, url_for
from database import call_procedure, call_procedure_list
from website.backend.company import company_bp

@company_bp.route('/positions', methods=['GET', 'POST'])
def positions():
    if 'user_id' not in session or session.get('user_type') != 'company':
        return redirect(url_for('auth.login'))
        
    company_id = session['user_id']
    
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            res = call_procedure('sp_Company_AddPosition', [
                request.form.get('position_id'), request.form.get('period_id'), company_id,
                request.form.get('position_title'), request.form.get('description'),
                request.form.get('requirements'), request.form.get('benefits', ''),
                request.form.get('max_students'), request.form.get('location'),
                request.form.get('working_hours', ''), request.form.get('salary', '')
            ])
            flash(res['message'], 'success' if res.get('success') else 'danger')
        elif action == 'edit':
            res = call_procedure('sp_Company_UpdatePosition', [
                request.form.get('position_id'), company_id, request.form.get('position_title'),
                request.form.get('description'), request.form.get('requirements'),
                request.form.get('benefits', ''), request.form.get('max_students'),
                request.form.get('location'), request.form.get('working_hours', ''), request.form.get('salary', '')
            ])
            flash(res['message'], 'success' if res.get('success') else 'danger')
        elif action == 'delete':
            res = call_procedure('sp_Company_DeletePosition', [request.form.get('position_id'), company_id])
            flash(res['message'], 'success' if res.get('success') else 'danger')
        return redirect(url_for('company_bp.positions'))

    data = {
        'user': session.get('user'),
        'company_name': session.get('user_name', session.get('user', {}).get('company_name', 'Doanh nghiệp')),
        'positions': call_procedure_list('sp_Company_GetPositions', [company_id]),
        'periods': call_procedure_list('sp_Student_GetActivePeriods'),
        'notifications': call_procedure_list('sp_GetNotifications', ['company', 5]),
        'notification_count': len(call_procedure_list('sp_GetNotifications', ['company', 5])) if call_procedure_list('sp_GetNotifications', ['company', 5]) else 0
    }
    return render_template('company/positions.html', **data)