from flask import flash, redirect, render_template, request, session, url_for

from config import get_db_connection
from database import call_procedure, call_procedure_list
from website.backend.admin import admin_bp
from website.backend.admin.dashboard import admin_required


def _get_all_notifications():
    conn = get_db_connection()
    if not conn:
        return []

    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT
                notification_id,
                sender_id,
                sender_type,
                receiver_type,
                title,
                content,
                link,
                DATE_FORMAT(created_at, '%%d/%%m/%%Y %%H:%%i') AS created_at_display
            FROM Notification
            ORDER BY created_at DESC
            """
        )
        return cursor.fetchall()
    except Exception as exc:
        print(f"Loi lay danh sach thong bao: {exc}")
        return []
    finally:
        cursor.close()
        conn.close()


@admin_bp.route('/forms-management', methods=['GET', 'POST'])
@admin_required
def forms_management():
    user = session.get('user') or {}

    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'add':
            result = call_procedure('sp_Admin_AddDocument', [
                request.form.get('period_id') or None,
                request.form.get('title'),
                request.form.get('description'),
                request.form.get('file_path'),
                request.form.get('file_type'),
                user.get('admin_id', 'ADMIN01'),
                'admin',
            ])
            if result and result.get('success') == 1:
                flash(result.get('message', 'Thêm biểu mẫu thành công!'), 'success')
            else:
                flash('Thêm biểu mẫu thất bại.', 'danger')

        elif action == 'delete':
            result = call_procedure('sp_Admin_DeleteDocument', [
                request.form.get('document_id'),
            ])
            if result and result.get('success') == 1:
                flash(result.get('message', 'Xóa biểu mẫu thành công!'), 'success')
            else:
                flash('Xóa biểu mẫu thất bại.', 'danger')

        return redirect(url_for('admin_bp.forms_management'))

    documents = call_procedure_list('sp_Admin_GetDocuments')
    periods = call_procedure_list('sp_Admin_GetAllPeriods')
    return render_template(
        'admin/forms_management.html',
        user=user,
        documents=documents,
        periods=periods,
    )


@admin_bp.route('/notifications-management', methods=['GET', 'POST'])
@admin_required
def notifications_management():
    user = session.get('user') or {}

    if request.method == 'POST':
        result = call_procedure('sp_Admin_SendNotification', [
            user.get('admin_id', 'ADMIN01'),
            request.form.get('receiver_type'),
            request.form.get('title'),
            request.form.get('content'),
            request.form.get('link') or None,
        ])
        if result and result.get('success') == 1:
            flash(result.get('message', 'Gửi thông báo thành công!'), 'success')
        else:
            flash('Gửi thông báo thất bại.', 'danger')
        return redirect(url_for('admin_bp.notifications_management'))

    notifications = _get_all_notifications()
    return render_template(
        'admin/notifications_management.html',
        user=user,
        notifications=notifications,
    )
