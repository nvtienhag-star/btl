# website/backend/student/schedule.py
from flask import render_template, session, redirect, url_for, flash
from database import call_procedure, call_procedure_list
from website.backend.student import student_bp
from datetime import datetime, timedelta


def get_vietnamese_day(weekday):
    """Chuyển đổi thứ trong tuần sang tiếng Việt"""
    days = ['Thứ 2', 'Thứ 3', 'Thứ 4', 'Thứ 5', 'Thứ 6', 'Thứ 7', 'Chủ nhật']
    return days[weekday]


@student_bp.route('/schedule')
def schedule():
    """Trang lịch thực tập"""
    if 'user' not in session or session.get('user_type') != 'student':
        flash('Vui lòng đăng nhập với tài khoản sinh viên!', 'warning')
        return redirect(url_for('auth.login'))
    
    student_id = session['user_id']
    schedule_data = call_procedure('sp_Student_GetSchedule', [student_id])
    
    # Tạo lịch chi tiết từ ngày bắt đầu đến ngày kết thúc
    calendar_weeks = []
    if schedule_data:
        start_date = schedule_data.get('internship_start_date')
        end_date = schedule_data.get('internship_end_date')
        working_hours = schedule_data.get('working_hours', '8h00 - 17h00')
        
        if start_date and end_date:
            # Chuyển đổi sang datetime nếu cần
            if isinstance(start_date, str):
                start_date = datetime.strptime(str(start_date), '%Y-%m-%d')
            if isinstance(end_date, str):
                end_date = datetime.strptime(str(end_date), '%Y-%m-%d')
            
            current = start_date
            week_num = 1
            
            while current <= end_date:
                week_days = []
                for i in range(7):
                    day = current + timedelta(days=i)
                    if day <= end_date:
                        # Kiểm tra ngày nghỉ (Thứ 7 và Chủ nhật)
                        is_weekend = day.weekday() >= 5  # 5=Saturday, 6=Sunday
                        week_days.append({
                            'date': day,
                            'date_str': day.strftime('%d/%m'),
                            'day_name': get_vietnamese_day(day.weekday()),
                            'is_weekend': is_weekend,
                            'working_hours': 'Nghỉ' if is_weekend else working_hours
                        })
                    else:
                        week_days.append(None)
                
                calendar_weeks.append({
                    'week_num': week_num,
                    'days': week_days
                })
                
                current += timedelta(days=7)
                week_num += 1
    
    notifications = call_procedure_list('sp_GetNotifications', ['student', 5])
    notification_count = len(notifications) if notifications else 0
    
    data = {
        'user': session['user'],
        'schedule': schedule_data,
        'calendar_weeks': calendar_weeks,
        'notifications': notifications,
        'notification_count': notification_count
    }
    
    return render_template('student/schedule.html', **data)