from flask import render_template, session, redirect, url_for, flash
from database import call_procedure_list
from website.backend.lecturer import lecturer_bp
from website.backend.lecturer.dashboard import lecturer_required


@lecturer_bp.route('/documents')
@lecturer_required
def documents():
    documents = call_procedure_list('sp_Lecturer_GetDocuments')
    notifications = call_procedure_list('sp_GetNotifications', ['lecturer', 5])

    data = {
        'user': session.get('user'),
        'documents': documents,
        'notifications': notifications,
        'notification_count': len(notifications) if notifications else 0
    }
    return render_template('lecturer/documents.html', **data)
