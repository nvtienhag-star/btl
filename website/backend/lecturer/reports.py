from flask import render_template, session, redirect, url_for, flash, request
from database import call_procedure, call_procedure_list
from website.backend.lecturer import lecturer_bp
from website.backend.lecturer.dashboard import lecturer_required


@lecturer_bp.route('/reports')
@lecturer_required
def reports():
    lecturer_id = session['user_id']
    reports = call_procedure_list('sp_Lecturer_GetPendingReports', [lecturer_id])
    notifications = call_procedure_list('sp_GetNotifications', ['lecturer', 5])

    data = {
        'user': session.get('user'),
        'reports': reports,
        'notifications': notifications,
        'notification_count': len(notifications) if notifications else 0
    }
    return render_template('lecturer/reports.html', **data)


@lecturer_bp.route('/reports/<int:report_id>/approve', methods=['POST'])
@lecturer_required
def approve_report(report_id):
    feedback = request.form.get('feedback', '').strip()
    result = call_procedure('sp_Lecturer_ApproveReport', [report_id, 'approved', feedback])

    if result and result.get('success') == 1:
        flash(result.get('message', 'Đã duyệt báo cáo!'), 'success')
    else:
        flash(result.get('message', 'Duyệt báo cáo thất bại!'), 'danger')
    return redirect(url_for('lecturer_bp.reports'))


@lecturer_bp.route('/reports/<int:report_id>/request-revision', methods=['POST'])
@lecturer_required
def request_revision(report_id):
    feedback = request.form.get('feedback', '').strip()
    if not feedback:
        flash('Vui lòng nhập nhận xét trước khi yêu cầu chỉnh sửa!', 'warning')
        return redirect(url_for('lecturer_bp.reports'))

    result = call_procedure('sp_Lecturer_ApproveReport', [report_id, 'rejected', feedback])
    if result and result.get('success') == 1:
        flash(result.get('message', 'Đã yêu cầu chỉnh sửa báo cáo!'), 'success')
    else:
        flash(result.get('message', 'Xử lý báo cáo thất bại!'), 'danger')
    return redirect(url_for('lecturer_bp.reports'))
