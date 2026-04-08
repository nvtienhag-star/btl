from flask import render_template, session, redirect, url_for, flash, request
from database import call_procedure, call_procedure_list
from website.backend.lecturer import lecturer_bp
from website.backend.lecturer.dashboard import lecturer_required


@lecturer_bp.route('/registrations')
@lecturer_required
def registrations():
    lecturer_id = session['user_id']
    registrations = call_procedure_list('sp_Lecturer_GetPendingRegistrations', [lecturer_id])
    notifications = call_procedure_list('sp_GetNotifications', ['lecturer', 5])

    data = {
        'user': session.get('user'),
        'registrations': registrations,
        'notifications': notifications,
        'notification_count': len(notifications) if notifications else 0
    }
    return render_template('lecturer/registrations.html', **data)


@lecturer_bp.route('/registrations/<int:registration_id>/approve', methods=['POST'])
@lecturer_required
def approve_registration(registration_id):
    student_id = request.form.get('student_id', '').strip()
    result = call_procedure('sp_Lecturer_ApproveRegistration', [registration_id, 'approved', None])
    if result and result.get('success') == 1:
        flash(
            result.get('message', 'Đã duyệt đăng ký! Bạn có thể chấm điểm và nhập nhận xét ngay.'),
            'success'
        )
        if student_id:
            return redirect(url_for('lecturer_bp.results', student_id=student_id))
    else:
        flash(result.get('message', 'Duyệt đăng ký thất bại!'), 'danger')
    return redirect(url_for('lecturer_bp.registrations'))


@lecturer_bp.route('/registrations/<int:registration_id>/reject', methods=['POST'])
@lecturer_required
def reject_registration(registration_id):
    reason = request.form.get('rejection_reason', '').strip()
    if not reason:
        flash('Vui lòng nhập lý do từ chối!', 'warning')
        return redirect(url_for('lecturer_bp.registrations'))

    result = call_procedure('sp_Lecturer_ApproveRegistration', [registration_id, 'rejected', reason])
    if result and result.get('success') == 1:
        flash(result.get('message', 'Đã từ chối đăng ký!'), 'success')
    else:
        flash(result.get('message', 'Từ chối đăng ký thất bại!'), 'danger')
    return redirect(url_for('lecturer_bp.registrations'))
