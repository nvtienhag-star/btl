from config import get_db_connection


def _fetch_all(query, params=None):
    conn = get_db_connection()
    if not conn:
        return []

    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(query, params or [])
        return cursor.fetchall()
    except Exception as exc:
        print(f"Loi truy van lecturer data: {exc}")
        return []
    finally:
        cursor.close()
        conn.close()


def _fetch_one(query, params=None):
    conn = get_db_connection()
    if not conn:
        return None

    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(query, params or [])
        return cursor.fetchone()
    except Exception as exc:
        print(f"Loi truy van lecturer detail: {exc}")
        return None
    finally:
        cursor.close()
        conn.close()


def get_assigned_students(lecturer_id, keyword=""):
    query = """
        SELECT
            t.student_id,
            t.student_name,
            t.class_name,
            t.cpa,
            t.student_email,
            t.student_phone,
            t.position_title,
            t.position_id,
            t.company_name,
            t.start_date,
            t.end_date,
            t.lecturer_score,
            t.company_score,
            t.final_score,
            t.lecturer_feedback,
            t.status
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
                c.company_name,
                DATE_FORMAT(per.internship_start_date, '%d/%m/%Y') AS start_date,
                DATE_FORMAT(per.internship_end_date, '%d/%m/%Y') AS end_date,
                per.internship_start_date AS sort_start_date,
                ir.lecturer_score,
                ir.company_score,
                ir.final_score,
                ir.lecturer_feedback,
                CASE
                    WHEN ir.final_score IS NOT NULL THEN 'Đã hoàn thành'
                    WHEN ir.lecturer_score IS NOT NULL THEN 'Đã chấm điểm'
                    ELSE 'Đang thực tập'
                END AS status
            FROM Internship_Position ip
            JOIN Internship_Registration reg ON ip.position_id = reg.position_id
            JOIN Student s ON reg.student_id = s.student_id
            JOIN Internship_Period per ON ip.period_id = per.period_id
            LEFT JOIN Company c ON ip.company_id = c.company_id
            LEFT JOIN Internship_Result ir
                ON s.student_id = ir.student_id
               AND ip.position_id = ir.position_id
            WHERE ip.lecturer_id = %s
              AND reg.status = 'approved'
    """
    params = [lecturer_id]

    if keyword:
        query += """
              AND (
                    s.student_id LIKE CONCAT('%', %s, '%')
                 OR s.student_name LIKE CONCAT('%', %s, '%')
                 OR s.class_name LIKE CONCAT('%', %s, '%')
              )
        """
        params.extend([keyword, keyword, keyword])

    query += """
        ) t
        ORDER BY t.sort_start_date DESC, t.student_name ASC
    """
    return _fetch_all(query, params)


def get_student_detail_for_lecturer(lecturer_id, student_id):
    query = """
        SELECT
            s.student_id,
            s.student_name,
            s.class_name,
            s.cpa,
            s.student_email,
            s.student_phone,
            s.student_address,
            ip.position_title,
            ip.description AS position_description,
            ip.position_id,
            c.company_name,
            c.company_address,
            c.company_phone,
            DATE_FORMAT(per.internship_start_date, '%d/%m/%Y') AS start_date,
            DATE_FORMAT(per.internship_end_date, '%d/%m/%Y') AS end_date,
            ir.lecturer_score,
            ir.company_score,
            ir.final_score,
            ir.lecturer_feedback,
            ir.company_feedback
        FROM Internship_Position ip
        JOIN Internship_Registration reg ON ip.position_id = reg.position_id
        JOIN Student s ON reg.student_id = s.student_id
        JOIN Internship_Period per ON ip.period_id = per.period_id
        LEFT JOIN Company c ON ip.company_id = c.company_id
        LEFT JOIN Internship_Result ir
            ON s.student_id = ir.student_id
           AND ip.position_id = ir.position_id
        WHERE ip.lecturer_id = %s
          AND reg.status = 'approved'
          AND s.student_id = %s
        ORDER BY per.internship_start_date DESC, reg.approved_date DESC
        LIMIT 1
    """
    return _fetch_one(query, [lecturer_id, student_id])


def update_assigned_student_result(lecturer_id, student_id, position_id, lecturer_score, feedback):
    conn = get_db_connection()
    if not conn:
        return {
            'success': 0,
            'message': 'Không thể kết nối database để cập nhật điểm.',
        }

    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT 1
            FROM Internship_Position ip
            JOIN Internship_Registration reg ON ip.position_id = reg.position_id
            WHERE ip.position_id = %s
              AND reg.student_id = %s
              AND ip.lecturer_id = %s
              AND reg.status = 'approved'
            LIMIT 1
            """,
            [position_id, student_id, lecturer_id],
        )
        assigned_row = cursor.fetchone()

        if not assigned_row:
            return {
                'success': 0,
                'message': 'Không tìm thấy sinh viên thuộc phạm vi phụ trách để cập nhật.',
            }

        cursor.execute(
            """
            INSERT INTO Internship_Result (student_id, position_id, lecturer_score, lecturer_feedback)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                lecturer_score = VALUES(lecturer_score),
                lecturer_feedback = VALUES(lecturer_feedback)
            """,
            [student_id, position_id, lecturer_score, feedback],
        )

        conn.commit()
        return {
            'success': 1,
            'message': 'Đã cập nhật điểm và nhận xét của giảng viên.',
        }
    except Exception as exc:
        print(f"Loi cap nhat diem lecturer: {exc}")
        return {
            'success': 0,
            'message': 'Cập nhật điểm thất bại.',
        }
    finally:
        cursor.close()
        conn.close()
