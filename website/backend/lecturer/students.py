from flask import render_template, session, redirect, url_for, flash, request
from database import call_procedure, call_procedure_list
from website.backend.lecturer import lecturer_bp
from website.backend.lecturer.dashboard import lecturer_required


@lecturer_bp.route('/students')
@lecturer_required
def students():
    lecturer_id = session.get('user_id')
    keyword = request.args.get('keyword', '').strip()

    print("DEBUG lecturer_id =", lecturer_id)
    print("DEBUG keyword =", keyword)

    if keyword:
        students = call_procedure_list('sp_Lecturer_SearchStudents', [lecturer_id, keyword])
    else:
        students = call_procedure_list('sp_Lecturer_GetStudents', [lecturer_id])

    print("DEBUG students =", students)

    notifications = call_procedure_list('sp_GetNotifications', ['lecturer', 5])
    data = {
        'user': session.get('user'),
        'students': students,
        'keyword': keyword,
        'notifications': notifications,
        'notification_count': len(notifications) if notifications else 0
    }
    return render_template('lecturer/students.html', **data)


@lecturer_bp.route('/students/<student_id>')
@lecturer_required
def student_detail(student_id):
    lecturer_id = session['user_id']
    student = call_procedure('sp_Lecturer_GetStudentDetail', [lecturer_id, student_id])
    notifications = call_procedure_list('sp_GetNotifications', ['lecturer', 5])

    if not student:
        flash('Không tìm thấy thông tin sinh viên hoặc sinh viên không thuộc phạm vi phụ trách!', 'danger')
        return redirect(url_for('lecturer_bp.students'))

    data = {
        'user': session.get('user'),
        'student': student,
        'notifications': notifications,
        'notification_count': len(notifications) if notifications else 0
    }
    return render_template('lecturer/student_detail.html', **data)
