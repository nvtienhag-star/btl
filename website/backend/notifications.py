# website/backend/notifications.py
from flask import Blueprint, render_template, session, redirect, url_for, flash
from database import call_procedure, call_procedure_list
from functools import wraps

# Tạo blueprint cho notifications
notifications_bp = Blueprint('notifications', __name__, url_prefix='/notifications')

# =====================================================
# HÀM KIỂM TRA ĐĂNG NHẬP
# =====================================================

def login_required(f):
    """Decorator yêu cầu đã đăng nhập"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            flash('Vui lòng đăng nhập để tiếp tục!', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


# =====================================================
# ROUTE THÔNG BÁO
# =====================================================

@notifications_bp.route('/')
@login_required
def index():
    """Trang danh sách thông báo"""
    receiver_type = session.get('user_type')
    
    # Lấy tất cả thông báo
    all_notifications = call_procedure_list('sp_GetNotifications', [receiver_type, 50])
    
    # Lấy thông báo mới nhất cho header
    recent_notifications = call_procedure_list('sp_GetNotifications', [receiver_type, 5])
    notification_count = len(recent_notifications) if recent_notifications else 0
    
    # Lấy thông tin user để hiển thị
    user_profile = None
    user_type = session.get('user_type')
    user_id = session.get('user_id')
    
    if user_type == 'student':
        user_profile = call_procedure('sp_Student_GetProfile', [user_id])
    elif user_type == 'lecturer':
        user_profile = call_procedure('sp_Lecturer_GetProfile', [user_id])
    elif user_type == 'company':
        user_profile = call_procedure('sp_Company_GetProfile', [user_id])
    else:
        user_profile = session.get('user')
    
    data = {
        'user': user_profile or session.get('user'),
        'notifications': all_notifications,
        'recent_notifications': recent_notifications,
        'notification_count': notification_count
    }
    
    return render_template('notifications.html', **data)


@notifications_bp.route('/<int:notification_id>')
@login_required
def detail(notification_id):
    """Trang chi tiết thông báo"""
    receiver_type = session.get('user_type')
    
    # Lấy chi tiết thông báo
    # Lưu ý: Bạn cần tạo stored procedure sp_GetNotificationById
    notification = call_procedure('sp_GetNotificationById', [notification_id])
    
    if not notification:
        flash('Không tìm thấy thông báo!', 'danger')
        return redirect(url_for('notifications.index'))
    
    # Lấy thông báo mới nhất cho header
    recent_notifications = call_procedure_list('sp_GetNotifications', [receiver_type, 5])
    notification_count = len(recent_notifications) if recent_notifications else 0
    
    # Lấy thông tin user
    user_profile = None
    user_type = session.get('user_type')
    user_id = session.get('user_id')
    
    if user_type == 'student':
        user_profile = call_procedure('sp_Student_GetProfile', [user_id])
    elif user_type == 'lecturer':
        user_profile = call_procedure('sp_Lecturer_GetProfile', [user_id])
    elif user_type == 'company':
        user_profile = call_procedure('sp_Company_GetProfile', [user_id])
    else:
        user_profile = session.get('user')
    
    data = {
        'user': user_profile or session.get('user'),
        'notification': notification,
        'recent_notifications': recent_notifications,
        'notification_count': notification_count
    }
    
    return render_template('notification_detail.html', **data)