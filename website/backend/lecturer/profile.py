from flask import render_template, session, redirect, url_for, flash
from database import call_procedure, call_procedure_list
from website.backend.lecturer import lecturer_bp
from website.backend.lecturer.dashboard import lecturer_required


@lecturer_bp.route('/profile')
@lecturer_required
def profile():
    lecturer_id = session['user_id']
    profile = call_procedure('sp_Lecturer_GetProfile', [lecturer_id])
    notifications = call_procedure_list('sp_GetNotifications', ['lecturer', 5])

    data = {
        'user': profile if profile else session.get('user'),
        'notifications': notifications,
        'notification_count': len(notifications) if notifications else 0
    }
    return render_template('lecturer/profile.html', **data)
