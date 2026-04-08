from flask import flash, redirect, render_template, request, session, url_for

from config import get_db_connection
from database import call_procedure, call_procedure_list
from website.backend.admin import admin_bp
from website.backend.admin.dashboard import admin_required


def _get_positions_for_assignment(period_id=None):
    conn = get_db_connection()
    if not conn:
        return []

    cursor = conn.cursor(dictionary=True)
    try:
        query = """
            SELECT
                ip.position_id,
                ip.period_id,
                ip.position_title,
                ip.status,
                c.company_name,
                COALESCE(l.lecturer_name, '') AS lecturer_name,
                COALESCE(l.lecturer_id, '') AS lecturer_id
            FROM Internship_Position ip
            JOIN Company c ON ip.company_id = c.company_id
            LEFT JOIN Lecturer l ON ip.lecturer_id = l.lecturer_id
        """
        params = []

        if period_id:
            query += " WHERE ip.period_id = %s"
            params.append(period_id)

        query += " ORDER BY ip.period_id, ip.position_id"
        cursor.execute(query, params)
        return cursor.fetchall()
    except Exception as exc:
        print(f"Loi lay danh sach vi tri phan cong: {exc}")
        return []
    finally:
        cursor.close()
        conn.close()


@admin_bp.route('/students-management', methods=['GET', 'POST'])
@admin_required
def students_management():
    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'add':
            result = call_procedure('sp_Admin_AddStudent', [
                request.form.get('student_id'),
                request.form.get('student_name'),
                request.form.get('student_email'),
                request.form.get('student_phone'),
                request.form.get('class_name'),
                request.form.get('cpa'),
            ])
            if result and result.get('success') == 1:
                flash(result.get('message', 'Thêm sinh viên thành công!'), 'success')
            else:
                flash(
                    'Thêm sinh viên thất bại. Kiểm tra trùng mã, trùng email hoặc dữ liệu không hợp lệ.',
                    'danger',
                )

        elif action == 'update':
            result = call_procedure('sp_Admin_UpdateStudent', [
                request.form.get('student_id'),
                request.form.get('student_name'),
                request.form.get('student_email'),
                request.form.get('student_phone'),
                request.form.get('class_name'),
                request.form.get('cpa'),
            ])
            if result and result.get('success') == 1:
                flash(result.get('message', 'Cập nhật sinh viên thành công!'), 'success')
            else:
                flash('Cập nhật sinh viên thất bại.', 'danger')

        elif action == 'delete':
            result = call_procedure('sp_Admin_DeleteStudent', [
                request.form.get('student_id'),
            ])
            if result and result.get('success') == 1:
                flash(result.get('message', 'Xóa sinh viên thành công!'), 'success')
            else:
                flash('Xóa sinh viên thất bại.', 'danger')

        return redirect(url_for('admin_bp.students_management'))

    students = call_procedure_list('sp_Admin_GetAllStudents')
    return render_template(
        'admin/students_management.html',
        user=session.get('user'),
        students=students,
    )


@admin_bp.route('/lecturers-management', methods=['GET', 'POST'])
@admin_required
def lecturers_management():
    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'add':
            result = call_procedure('sp_Admin_AddLecturer', [
                request.form.get('lecturer_id'),
                request.form.get('lecturer_name'),
                request.form.get('lecturer_email'),
                request.form.get('lecturer_phone'),
                request.form.get('lecturer_faculty'),
            ])
            if result and result.get('success') == 1:
                flash(result.get('message', 'Thêm giảng viên thành công!'), 'success')
            else:
                flash(
                    'Thêm giảng viên thất bại. Kiểm tra trùng mã, trùng email hoặc dữ liệu không hợp lệ.',
                    'danger',
                )

        elif action == 'update':
            result = call_procedure('sp_Admin_UpdateLecturer', [
                request.form.get('lecturer_id'),
                request.form.get('lecturer_name'),
                request.form.get('lecturer_email'),
                request.form.get('lecturer_phone'),
                request.form.get('lecturer_faculty'),
            ])
            if result and result.get('success') == 1:
                flash(result.get('message', 'Cập nhật giảng viên thành công!'), 'success')
            else:
                flash('Cập nhật giảng viên thất bại.', 'danger')

        elif action == 'delete':
            result = call_procedure('sp_Admin_DeleteLecturer', [
                request.form.get('lecturer_id'),
            ])
            if result and result.get('success') == 1:
                flash(result.get('message', 'Xóa giảng viên thành công!'), 'success')
            else:
                flash('Xóa giảng viên thất bại.', 'danger')

        return redirect(url_for('admin_bp.lecturers_management'))

    lecturers = call_procedure_list('sp_Admin_GetAllLecturers')
    return render_template(
        'admin/lecturers_management.html',
        user=session.get('user'),
        lecturers=lecturers,
    )


@admin_bp.route('/companies-management', methods=['GET', 'POST'])
@admin_required
def companies_management():
    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'add':
            result = call_procedure('sp_Admin_AddCompany', [
                request.form.get('company_id'),
                request.form.get('company_name'),
                request.form.get('company_email'),
                request.form.get('company_phone'),
                request.form.get('company_address'),
                request.form.get('representative_name'),
                request.form.get('field_of_activity'),
            ])
            if result and result.get('success') == 1:
                flash(result.get('message', 'Thêm doanh nghiệp thành công!'), 'success')
            else:
                flash(
                    'Thêm doanh nghiệp thất bại. Kiểm tra trùng mã, trùng email hoặc dữ liệu không hợp lệ.',
                    'danger',
                )

        elif action == 'update':
            result = call_procedure('sp_Admin_UpdateCompany', [
                request.form.get('company_id'),
                request.form.get('company_name'),
                request.form.get('company_email'),
                request.form.get('company_phone'),
                request.form.get('company_address'),
                request.form.get('representative_name'),
                request.form.get('field_of_activity'),
                request.form.get('status'),
            ])
            if result and result.get('success') == 1:
                flash(result.get('message', 'Cập nhật doanh nghiệp thành công!'), 'success')
            else:
                flash('Cập nhật doanh nghiệp thất bại.', 'danger')

        elif action == 'delete':
            result = call_procedure('sp_Admin_DeleteCompany', [
                request.form.get('company_id'),
            ])
            if result and result.get('success') == 1:
                flash(result.get('message', 'Xóa doanh nghiệp thành công!'), 'success')
            else:
                flash('Xóa doanh nghiệp thất bại.', 'danger')

        return redirect(url_for('admin_bp.companies_management'))

    companies = call_procedure_list('sp_Admin_GetAllCompanies')
    return render_template(
        'admin/companies_management.html',
        user=session.get('user'),
        companies=companies,
    )


@admin_bp.route('/lecturer-assignment', methods=['GET', 'POST'])
@admin_required
def lecturer_assignment():
    selected_period_id = request.args.get('period_id') or request.form.get('period_id')

    if request.method == 'POST':
        result = call_procedure('sp_Admin_AssignLecturer', [
            request.form.get('position_id'),
            request.form.get('lecturer_id'),
        ])
        if result and result.get('success') == 1:
            flash(result.get('message', 'Phân công giảng viên thành công!'), 'success')
        else:
            flash('Phân công giảng viên thất bại.', 'danger')
        return redirect(url_for('admin_bp.lecturer_assignment', period_id=selected_period_id or ''))

    periods = call_procedure_list('sp_Admin_GetAllPeriods')
    lecturers = call_procedure_list('sp_Admin_GetAllLecturers')

    if not selected_period_id and periods:
        selected_period_id = periods[0].get('period_id')

    positions = _get_positions_for_assignment(selected_period_id)
    return render_template(
        'admin/lecturer_assignment.html',
        user=session.get('user'),
        periods=periods,
        lecturers=lecturers,
        positions=positions,
        selected_period_id=selected_period_id,
    )
