from flask import flash, redirect, render_template, request, session, url_for

from config import get_db_connection
from database import call_procedure
from website.backend.admin import admin_bp
from website.backend.admin.dashboard import admin_required


def _get_periods_for_management():
    conn = get_db_connection()
    if not conn:
        return []

    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT
                period_id,
                period_name,
                semester,
                academic_year,
                DATE_FORMAT(registration_start_date, '%%Y-%%m-%%d') AS registration_start_date,
                DATE_FORMAT(registration_end_date, '%%Y-%%m-%%d') AS registration_end_date,
                DATE_FORMAT(internship_start_date, '%%Y-%%m-%%d') AS internship_start_date,
                DATE_FORMAT(internship_end_date, '%%Y-%%m-%%d') AS internship_end_date,
                DATE_FORMAT(registration_start_date, '%%d/%%m/%%Y') AS reg_start_display,
                DATE_FORMAT(registration_end_date, '%%d/%%m/%%Y') AS reg_end_display,
                DATE_FORMAT(internship_start_date, '%%d/%%m/%%Y') AS intern_start_display,
                DATE_FORMAT(internship_end_date, '%%d/%%m/%%Y') AS intern_end_display,
                is_active,
                description
            FROM Internship_Period
            ORDER BY period_id DESC
            """
        )
        return cursor.fetchall()
    except Exception as exc:
        print(f"Loi lay danh sach dot thuc tap: {exc}")
        return []
    finally:
        cursor.close()
        conn.close()


def _update_period(period_form):
    return call_procedure('sp_Admin_UpdatePeriod', [
        period_form.get('period_id'),
        period_form.get('period_name'),
        period_form.get('semester'),
        period_form.get('academic_year'),
        period_form.get('registration_start_date'),
        period_form.get('registration_end_date'),
        period_form.get('internship_start_date'),
        period_form.get('internship_end_date'),
        period_form.get('description'),
        1 if period_form.get('is_active') == '1' else 0,
    ])


@admin_bp.route('/periods-management', methods=['GET', 'POST'])
@admin_required
def periods_management():
    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'add':
            result = call_procedure('sp_Admin_AddPeriod', [
                request.form.get('period_id'),
                request.form.get('period_name'),
                request.form.get('semester'),
                request.form.get('academic_year'),
                request.form.get('registration_start_date'),
                request.form.get('registration_end_date'),
                request.form.get('internship_start_date'),
                request.form.get('internship_end_date'),
                request.form.get('description'),
            ])
            if result and result.get('success') == 1:
                flash(result.get('message', 'Thêm đợt thực tập thành công!'), 'success')
            else:
                flash('Thêm đợt thực tập thất bại.', 'danger')

        elif action == 'update':
            result = call_procedure('sp_Admin_UpdatePeriod', [
                request.form.get('period_id'),
                request.form.get('period_name'),
                request.form.get('semester'),
                request.form.get('academic_year'),
                request.form.get('registration_start_date'),
                request.form.get('registration_end_date'),
                request.form.get('internship_start_date'),
                request.form.get('internship_end_date'),
                request.form.get('description'),
                1 if request.form.get('is_active') == '1' else 0,
            ])
            if result and result.get('success') == 1:
                flash(result.get('message', 'Cập nhật đợt thực tập thành công!'), 'success')
            else:
                flash('Cập nhật đợt thực tập thất bại.', 'danger')

        elif action == 'delete':
            result = call_procedure('sp_Admin_DeletePeriod', [
                request.form.get('period_id'),
            ])
            if result and result.get('success') == 1:
                flash(result.get('message', 'Xóa đợt thực tập thành công!'), 'success')
            else:
                flash('Xóa đợt thực tập thất bại.', 'danger')

        return redirect(url_for('admin_bp.periods_management'))

    periods = _get_periods_for_management()
    return render_template(
        'admin/periods_management.html',
        user=session.get('user'),
        periods=periods,
    )


@admin_bp.route('/periods-schedule')
@admin_required
def periods_schedule():
    periods = _get_periods_for_management()
    return render_template(
        'admin/periods_schedule.html',
        user=session.get('user'),
        periods=periods,
    )


@admin_bp.route('/periods-schedule/update', methods=['POST'])
@admin_required
def update_period_schedule():
    result = _update_period(request.form)
    if result and result.get('success') == 1:
        flash('Cập nhật thời gian đợt thực tập thành công!', 'success')
    else:
        flash('Cập nhật thời gian đợt thực tập thất bại.', 'danger')
    return redirect(url_for('admin_bp.periods_schedule'))


@admin_bp.route('/periods-status')
@admin_required
def periods_status():
    periods = _get_periods_for_management()
    return render_template(
        'admin/periods_status.html',
        user=session.get('user'),
        periods=periods,
    )


@admin_bp.route('/periods-status/update', methods=['POST'])
@admin_required
def update_period_status():
    result = _update_period(request.form)
    if result and result.get('success') == 1:
        flash('Cập nhật trạng thái đợt thực tập thành công!', 'success')
    else:
        flash('Cập nhật trạng thái đợt thực tập thất bại.', 'danger')
    return redirect(url_for('admin_bp.periods_status'))
