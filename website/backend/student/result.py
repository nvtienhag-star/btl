from flask import render_template, session, redirect, url_for, flash
from website.backend.student import student_bp
from database import call_procedure_list
from config import get_db_connection


def _get_latest_student_result(student_id):
    conn = get_db_connection()
    if not conn:
        return None

    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT
                ir.lecturer_score,
                ir.company_score,
                ir.final_score,
                ir.lecturer_feedback,
                ir.company_feedback,
                ip.position_title,
                c.company_name,
                per.internship_start_date,
                per.internship_end_date
            FROM Internship_Result ir
            JOIN Internship_Position ip ON ir.position_id = ip.position_id
            JOIN Internship_Registration reg
                ON reg.student_id = ir.student_id
               AND reg.position_id = ir.position_id
            JOIN Company c ON ip.company_id = c.company_id
            JOIN Internship_Period per ON ip.period_id = per.period_id
            WHERE ir.student_id = %s
              AND reg.status = 'approved'
            ORDER BY per.internship_start_date DESC, reg.approved_date DESC
            LIMIT 1
            """,
            [student_id],
        )
        return cursor.fetchone()
    except Exception as exc:
        print(f"Loi lay ket qua sinh vien: {exc}")
        return None
    finally:
        cursor.close()
        conn.close()


@student_bp.route('/results')
def results():
    if 'user' not in session or session.get('user_type') != 'student':
        flash('Vui lòng đăng nhập với tài khoản sinh viên!', 'warning')
        return redirect(url_for('auth.login'))

    student_id = session['user_id']
    result = _get_latest_student_result(student_id)

    notifications = call_procedure_list('sp_GetNotifications', ['student', 5])
    notification_count = len(notifications) if notifications else 0

    data = {
        'user': session['user'],
        'result': result,
        'notifications': notifications,
        'notification_count': notification_count
    }

    return render_template('student/results.html', **data)
