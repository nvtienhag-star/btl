from flask import flash, redirect, render_template, request, session, url_for

from database import call_procedure, call_procedure_list
from website.backend.admin import admin_bp
from website.backend.admin.dashboard import admin_required


@admin_bp.route('/company-positions')
@admin_required
def company_positions():
    positions = call_procedure_list('sp_Admin_GetPendingPositions')
    return render_template(
        'admin/company_positions.html',
        user=session.get('user'),
        positions=positions,
    )


@admin_bp.route('/company-position/<position_id>')
@admin_required
def company_position_detail(position_id):
    position = call_procedure('sp_Student_GetPositionDetail', [position_id])
    return render_template(
        'admin/company_position_detail.html',
        user=session.get('user'),
        position=position,
        position_id=position_id,
    )


@admin_bp.route('/company-position/approve', methods=['POST'])
@admin_required
def approve_company_position():
    position_id = request.form.get('position_id', '')
    result = call_procedure('sp_Admin_ApprovePosition', [position_id, 'approved', None])
    if result and result.get('success') == 1:
        flash(result.get('message', 'Đã duyệt vị trí!'), 'success')
    else:
        flash('Duyệt vị trí thất bại.', 'danger')
    return redirect(url_for('admin_bp.company_positions'))


@admin_bp.route('/company-position/reject', methods=['POST'])
@admin_required
def reject_company_position():
    position_id = request.form.get('position_id', '')
    reason = request.form.get('reason', '').strip()
    result = call_procedure('sp_Admin_ApprovePosition', [position_id, 'rejected', reason])
    if result and result.get('success') == 1:
        flash(result.get('message', 'Đã từ chối vị trí!'), 'warning')
    else:
        flash('Từ chối vị trí thất bại.', 'danger')
    return redirect(url_for('admin_bp.company_positions'))
