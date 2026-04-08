from flask import render_template, request, session, flash, redirect, url_for
from config import get_db_connection
from database import call_procedure, call_procedure_list
from website.backend.company import company_bp


def _get_company_students_for_results(company_id):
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
                t.position_id,
                t.position_title,
                t.approved_date,
                t.register_date,
                t.company_score,
                t.company_feedback,
                t.final_score,
                t.confirmed_date,
                t.confirmation_notes,
                CASE
                    WHEN t.final_score IS NOT NULL
                         OR COALESCE(t.confirmation_notes, '') LIKE '%Đã hoàn thành%'
                    THEN 'Đã hoàn thành'
                    ELSE 'Đang thực tập'
                END AS status_text
            FROM (
                SELECT DISTINCT
                    s.student_id,
                    s.student_name,
                    s.class_name,
                    ip.position_id,
                    ip.position_title,
                    DATE_FORMAT(reg.approved_date, '%d/%m/%Y') AS approved_date,
                    DATE_FORMAT(reg.register_date, '%d/%m/%Y') AS register_date,
                    reg.approved_date AS approved_sort_date,
                    reg.register_date AS register_sort_date,
                    ir.company_score,
                    ir.company_feedback,
                    ir.final_score,
                    DATE_FORMAT(cc.confirmed_date, '%d/%m/%Y') AS confirmed_date,
                    cc.notes AS confirmation_notes
                FROM Internship_Position ip
                JOIN Internship_Registration reg
                    ON ip.position_id = reg.position_id
                JOIN Student s
                    ON reg.student_id = s.student_id
                LEFT JOIN Internship_Result ir
                    ON ir.student_id = s.student_id
                   AND ir.position_id = ip.position_id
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
        print(f"Loi lay ket qua danh gia cong ty: {exc}")
        return []
    finally:
        cursor.close()
        conn.close()


def _save_company_evaluation(student_id, position_id, company_score, feedback):
    conn = get_db_connection()
    if not conn:
        return {'success': 0, 'message': 'Không thể kết nối database.'}

    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            INSERT INTO Internship_Result (student_id, position_id, company_score, company_feedback)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                company_score = VALUES(company_score),
                company_feedback = VALUES(company_feedback)
            """,
            [student_id, position_id, company_score, feedback],
        )
        conn.commit()
        return {'success': 1, 'message': 'Đã cập nhật điểm!'}
    except Exception as exc:
        print(f"Loi cap nhat diem cong ty: {exc}")
        return {'success': 0, 'message': 'Cập nhật điểm thất bại.'}
    finally:
        cursor.close()
        conn.close()


def _confirm_company_completion(student_id, position_id):
    conn = get_db_connection()
    if not conn:
        return {'success': 0, 'message': 'Không thể kết nối database.'}

    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            INSERT INTO Company_Confirmation (student_id, position_id, is_accepted, confirmed_date, notes)
            VALUES (%s, %s, TRUE, NOW(), 'Đã hoàn thành đợt thực tập')
            ON DUPLICATE KEY UPDATE
                is_accepted = TRUE,
                confirmed_date = NOW(),
                notes = CASE
                    WHEN COALESCE(notes, '') LIKE '%Đã hoàn thành%'
                    THEN notes
                    WHEN COALESCE(notes, '') = ''
                    THEN 'Đã hoàn thành đợt thực tập'
                    ELSE CONCAT(notes, ' - Đã hoàn thành đợt thực tập')
                END
            """,
            [student_id, position_id],
        )
        conn.commit()
        return {'success': 1, 'message': 'Đã xác nhận hoàn thành!'}
    except Exception as exc:
        print(f"Loi xac nhan hoan thanh cong ty: {exc}")
        return {'success': 0, 'message': 'Xác nhận hoàn thành thất bại.'}
    finally:
        cursor.close()
        conn.close()


@company_bp.route('/results', methods=['GET', 'POST'])
def results():
    if 'user_id' not in session or session.get('user_type') != 'company':
        return redirect(url_for('auth.login'))

    company_id = session['user_id']

    if request.method == 'POST':
        action = request.form.get('action')
        student_id = request.form.get('student_id')
        position_id = request.form.get('position_id')

        if action == 'evaluate':
            company_score = request.form.get('company_score')
            feedback = request.form.get('feedback')
            res = _save_company_evaluation(student_id, position_id, company_score, feedback)
            flash(res['message'], 'success' if res.get('success') == 1 else 'danger')

        elif action == 'complete':
            res = _confirm_company_completion(student_id, position_id)
            flash(res['message'], 'success' if res.get('success') == 1 else 'danger')

        return redirect(url_for('company_bp.results'))

    company_info = call_procedure('sp_Company_GetProfile', [company_id])
    if company_info:
        session['user'] = company_info

    notifications = call_procedure_list('sp_GetNotifications', ['company', 5])

    data = {
        'user': session.get('user'),
        'company_name': session.get('user_name', session.get('user', {}).get('company_name', 'Doanh nghiệp')),
        'students': _get_company_students_for_results(company_id),
        'notifications': notifications,
        'notification_count': len(notifications) if notifications else 0,
    }
    return render_template('company/results.html', **data)
