from flask import render_template, session, redirect, url_for
from config import get_db_connection
from database import call_procedure, call_procedure_list
from website.backend.company import company_bp


def _get_company_approved_students(company_id):
    conn = get_db_connection()
    if not conn:
        return []

    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT
                t.student_id,
                t.student_name,
                t.class_name,
                t.cpa,
                t.student_email,
                t.student_phone,
                t.position_title,
                t.position_id,
                t.approved_date,
                t.register_date,
                t.confirmed,
                t.confirmed_date,
                t.confirmation_notes
            FROM (
                SELECT DISTINCT
                    s.student_id,
                    s.student_name,
                    s.class_name,
                    s.cpa,
                    s.student_email,
                    s.student_phone,
                    ip.position_title,
                    ip.position_id,
                    DATE_FORMAT(reg.approved_date, '%d/%m/%Y') AS approved_date,
                    DATE_FORMAT(reg.register_date, '%d/%m/%Y') AS register_date,
                    reg.approved_date AS approved_sort_date,
                    reg.register_date AS register_sort_date,
                    cc.is_accepted AS confirmed,
                    DATE_FORMAT(cc.confirmed_date, '%d/%m/%Y') AS confirmed_date,
                    cc.notes AS confirmation_notes
                FROM Internship_Position ip
                JOIN Internship_Registration reg
                    ON ip.position_id = reg.position_id
                JOIN Student s
                    ON reg.student_id = s.student_id
                LEFT JOIN Company_Confirmation cc
                    ON cc.student_id = s.student_id
                   AND cc.position_id = ip.position_id
                WHERE ip.company_id = %s
                  AND reg.status = 'approved'
            ) AS t
            ORDER BY COALESCE(t.approved_sort_date, t.register_sort_date) DESC, t.student_name ASC
            """,
            [company_id],
        )
        return cursor.fetchall()
    except Exception as exc:
        print(f"Loi lay danh sach sinh vien cong ty: {exc}")
        return []
    finally:
        cursor.close()
        conn.close()


@company_bp.route('/students')
def students():
    if 'user_id' not in session or session.get('user_type') != 'company':
        return redirect(url_for('auth.login'))

    company_id = session['user_id']
    company_info = call_procedure('sp_Company_GetProfile', [company_id])
    if company_info:
        session['user'] = company_info

    notifications = call_procedure_list('sp_GetNotifications', ['company', 5])

    data = {
        'user': session.get('user'),
        'company_name': session.get('user_name', session.get('user', {}).get('company_name', 'Doanh nghiệp')),
        'students': _get_company_approved_students(company_id),
        'notifications': notifications,
        'notification_count': len(notifications) if notifications else 0,
    }
    return render_template('company/students.html', **data)
