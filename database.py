# database.py
from config import get_db_connection

def call_procedure(proc_name, params=None):
    """Gọi stored procedure và trả về kết quả"""
    conn = get_db_connection()
    if not conn:
        return None
    
    cursor = conn.cursor(dictionary=True)
    try:
        if params:
            cursor.callproc(proc_name, params)
        else:
            cursor.callproc(proc_name)
        
        # Lấy tất cả kết quả
        results = []
        for result in cursor.stored_results():
            rows = result.fetchall()
            if rows:
                results.extend(rows)
        
        # Nếu chỉ có 1 kết quả, trả về kết quả đầu tiên, nếu nhiều thì trả về list
        if len(results) == 1:
            return results[0]
        elif len(results) > 1:
            return results
        return None
    except Exception as e:
        print(f"Lỗi gọi procedure {proc_name}: {e}")
        return None
    finally:
        cursor.close()
        conn.close()


def call_procedure_list(proc_name, params=None):
    """Gọi stored procedure và trả về danh sách kết quả"""
    conn = get_db_connection()
    if not conn:
        return []
    
    cursor = conn.cursor(dictionary=True)
    try:
        if params:
            cursor.callproc(proc_name, params)
        else:
            cursor.callproc(proc_name)
        
        # Lấy tất cả kết quả
        results = []
        for result in cursor.stored_results():
            rows = result.fetchall()
            results.extend(rows)
        
        return results
    except Exception as e:
        print(f"Lỗi gọi procedure {proc_name}: {e}")
        return []
    finally:
        cursor.close()
        conn.close()