from flask import render_template, session, redirect, url_for, flash
from functools import wraps
from website.backend.admin import admin_bp


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session or session.get('user_type') != 'admin':
            flash('Vui long dang nhap voi tai khoan admin!', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    return render_template('admin/dashboard.html', user=session.get('user'))


@admin_bp.route('/profile')
@admin_required
def profile():
    return render_template('admin/profile.html', user=session.get('user'))


@admin_bp.route('/change-password')
@admin_required
def change_password():
    return redirect(url_for('auth.change_password'))
