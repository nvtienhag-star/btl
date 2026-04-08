from flask import render_template, session, redirect, url_for, flash, request
from database import call_procedure_list
from website.backend.lecturer import lecturer_bp
from website.backend.lecturer.dashboard import lecturer_required
from website.backend.lecturer.data_access import (
    get_assigned_students,
    update_assigned_student_result,
)


@lecturer_bp.route('/results')
@lecturer_required
def results():
    lecturer_id = session['user_id']
    focus_student_id = request.args.get('student_id', '').strip()
    students = get_assigned_students(lecturer_id)
    if focus_student_id:
        students = [s for s in students if s.get('student_id') == focus_student_id]
    notifications = call_procedure_list('sp_GetNotifications', ['lecturer', 5])

    data = {
        'user': session.get('user'),
        'students': students,
        'focus_student_id': focus_student_id,
        'notifications': notifications,
        'notification_count': len(notifications) if notifications else 0
    }
    return render_template('lecturer/results.html', **data)


@lecturer_bp.route('/results/update', methods=['POST'])
@lecturer_required
def update_result():
    lecturer_id = session['user_id']
    student_id = request.form.get('student_id')
    position_id = request.form.get('position_id')
    lecturer_score = request.form.get('lecturer_score')
    feedback = request.form.get('feedback', '').strip()

    if not student_id or not position_id or lecturer_score in (None, ''):
        flash('Thiếu thông tin để cập nhật điểm!', 'warning')
        return redirect(url_for('lecturer_bp.results'))

    try:
        score_value = float(lecturer_score)
        if score_value < 0 or score_value > 10:
            raise ValueError
    except ValueError:
        flash('Điểm học thuật phải nằm trong khoảng từ 0 đến 10!', 'danger')
        return redirect(url_for('lecturer_bp.results'))

    result = update_assigned_student_result(
        lecturer_id,
        student_id,
        position_id,
        score_value,
        feedback,
    )
    if result and result.get('success') == 1:
        flash(result.get('message', 'Đã cập nhật điểm!'), 'success')
    else:
        flash(result.get('message', 'Cập nhật điểm thất bại!'), 'danger')
    return redirect(url_for('lecturer_bp.results'))
