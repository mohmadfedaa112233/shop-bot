import sqlite3
from datetime import datetime

DB_PATH = 'shop_bot.db'

def get_connection():
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    # جدول الطلبات
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            username TEXT,
            service TEXT,
            amount TEXT,
            total INTEGER,
            status TEXT DEFAULT 'pending',
            date TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # جدول المستخدمين
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE NOT NULL,
            username TEXT,
            balance INTEGER DEFAULT 0,
            points INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # جدول الشحن التلقائي
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS auto_recharge (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE NOT NULL,
            phone_number TEXT NOT NULL,
            provider TEXT NOT NULL,
            amount INTEGER NOT NULL,
            recharge_day INTEGER NOT NULL,
            last_recharged TEXT,
            next_recharge TEXT,
            status TEXT DEFAULT 'active',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # جدول المنتجات
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            price INTEGER DEFAULT 0,
            price_usd INTEGER DEFAULT 0,
            is_price_fixed BOOLEAN DEFAULT 1,
            is_active BOOLEAN DEFAULT 1,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # جدول الإدمن
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE NOT NULL,
            username TEXT,
            role TEXT DEFAULT 'admin',
            can_confirm_orders BOOLEAN DEFAULT 0,
            can_cancel_orders BOOLEAN DEFAULT 0,
            can_view_stats BOOLEAN DEFAULT 1,
            can_manage_admins BOOLEAN DEFAULT 0,
            can_broadcast BOOLEAN DEFAULT 0,
            can_edit_services BOOLEAN DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # جدول الاستردادات
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS refunds (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            user_id INTEGER NOT NULL,
            username TEXT,
            reason TEXT,
            amount INTEGER,
            status TEXT DEFAULT 'pending',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # منتجات افتراضية
    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        default_products = [
            ('سيرياتيل', 'mobile', 'شحن رصيد سيرياتيل', 0, 0, 1),
            ('MTN', 'mobile', 'شحن رصيد MTN', 0, 0, 1),
            ('واتساب', 'chat_app', 'شحن رصيد واتساب', 0, 0, 1),
            ('تيليغرام', 'chat_app', 'شحن رصيد تيليغرام', 0, 0, 1),
            ('فيسبوك ماسنجر', 'chat_app', 'شحن رصيد ماسنجر', 0, 0, 1),
            ('سناب شات', 'chat_app', 'شحن رصيد سناب شات', 0, 0, 1)
        ]
        cursor.executemany('''
            INSERT INTO products (name, category, description, price, price_usd, is_price_fixed)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', default_products)
    
    conn.commit()
    conn.close()

# ========== ORDERS ==========
def save_order(user_id, username, service, amount, total, status='pending'):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO orders (user_id, username, service, amount, total, status)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (user_id, username, service, amount, total, status))
    conn.commit()
    order_id = cursor.lastrowid
    conn.close()
    return order_id

def get_user_orders(user_id, limit=10):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, service, amount, total, status, date
        FROM orders WHERE user_id = ? ORDER BY id DESC LIMIT ?
    ''', (user_id, limit))
    orders = cursor.fetchall()
    conn.close()
    return orders

def get_pending_orders():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, user_id, username, service, amount, total, date
        FROM orders WHERE status = 'pending' ORDER BY id DESC
    ''')
    orders = cursor.fetchall()
    conn.close()
    return orders

def get_order_by_id(order_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id, user_id, service, amount, total, status FROM orders WHERE id = ?', (order_id,))
    order = cursor.fetchone()
    conn.close()
    return order

def update_order_status(order_id, status):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('UPDATE orders SET status = ? WHERE id = ?', (status, order_id))
    conn.commit()
    conn.close()

def get_admin_stats():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM orders")
    total_orders = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM orders WHERE status = 'pending'")
    pending = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM orders WHERE status = 'completed'")
    completed = cursor.fetchone()[0]
    cursor.execute("SELECT SUM(total) FROM orders WHERE status = 'completed'")
    profit = cursor.fetchone()[0] or 0
    cursor.execute("SELECT COUNT(DISTINCT user_id) FROM orders")
    users = cursor.fetchone()[0]
    conn.close()
    return {'total_orders': total_orders, 'pending': pending, 'completed': completed, 'profit': profit, 'users': users}

def get_user_first_order(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT date FROM orders WHERE user_id = ? ORDER BY id ASC LIMIT 1', (user_id,))
    order = cursor.fetchone()
    conn.close()
    return order

# ========== AUTO RECHARGE ==========
def save_auto_recharge(user_id, phone_number, provider, amount, recharge_day):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT OR REPLACE INTO auto_recharge
        (user_id, phone_number, provider, amount, recharge_day, status)
        VALUES (?, ?, ?, ?, ?, 'active')
    ''', (user_id, phone_number, provider, amount, recharge_day))
    conn.commit()
    conn.close()

def get_auto_recharge(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM auto_recharge WHERE user_id = ?', (user_id,))
    data = cursor.fetchone()
    conn.close()
    return data

def get_all_active_recharges():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM auto_recharge WHERE status = "active"')
    data = cursor.fetchall()
    conn.close()
    return data

def update_recharge_date(user_id, last_date, next_date):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE auto_recharge SET last_recharged = ?, next_recharge = ? WHERE user_id = ?
    ''', (last_date, next_date, user_id))
    conn.commit()
    conn.close()

def cancel_auto_recharge(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('UPDATE auto_recharge SET status = "cancelled" WHERE user_id = ?', (user_id,))
    conn.commit()
    conn.close()

# ========== PRODUCTS ==========
CATEGORIES = {
    'mobile': '📱 شحن جوال',
    'chat_app': '💬 تطبيقات دردشة',
    'game': '🎮 ألعاب',
    'subscription': '📺 اشتراكات'
}

def add_product(name, category, description, price, price_usd, is_price_fixed=1):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO products (name, category, description, price, price_usd, is_price_fixed)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (name, category, description, price, price_usd, is_price_fixed))
    conn.commit()
    product_id = cursor.lastrowid
    conn.close()
    return product_id

def get_all_products():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id, name, category, description, price, price_usd, is_price_fixed FROM products WHERE is_active = 1 ORDER BY category, name')
    products = cursor.fetchall()
    conn.close()
    return products

def get_all_products_admin():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id, name, category, description, price, price_usd, is_price_fixed, is_active FROM products ORDER BY category, name')
    products = cursor.fetchall()
    conn.close()
    return products

def get_products_by_category(category):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id, name, category, description, price, price_usd, is_price_fixed FROM products WHERE category = ? AND is_active = 1', (category,))
    products = cursor.fetchall()
    conn.close()
    return products

def get_product(product_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM products WHERE id = ?', (product_id,))
    product = cursor.fetchone()
    conn.close()
    return product

def update_product(product_id, name, category, description, price, price_usd, is_price_fixed):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE products SET 
            name=?, category=?, description=?, 
            price=?, price_usd=?, is_price_fixed=?,
            updated_at=CURRENT_TIMESTAMP
        WHERE id=?
    ''', (name, category, description, price, price_usd, is_price_fixed, product_id))
    conn.commit()
    conn.close()

def toggle_product(product_id, is_active):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('UPDATE products SET is_active = ? WHERE id = ?', (is_active, product_id))
    conn.commit()
    conn.close()

def delete_product(product_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM products WHERE id = ?', (product_id,))
    conn.commit()
    conn.close()

def get_product_categories():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT DISTINCT category FROM products')
    categories = [row[0] for row in cursor.fetchall()]
    conn.close()
    return categories

# ========== REFUNDS ==========
def add_refund(order_id, user_id, username, reason, amount):
    """إضافة طلب استرداد"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO refunds (order_id, user_id, username, reason, amount, status)
        VALUES (?, ?, ?, ?, ?, 'pending')
    ''', (order_id, user_id, username, reason, amount))
    conn.commit()
    refund_id = cursor.lastrowid
    conn.close()
    return refund_id

def get_user_refunds(user_id):
    """جلب طلبات الاسترداد لمستخدم"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, order_id, reason, amount, status, created_at
        FROM refunds WHERE user_id = ? ORDER BY id DESC
    ''', (user_id,))
    refunds = cursor.fetchall()
    conn.close()
    return refunds

def get_pending_refunds():
    """جلب طلبات الاسترداد المعلقة"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, order_id, user_id, username, reason, amount, created_at
        FROM refunds WHERE status = 'pending' ORDER BY id DESC
    ''')
    refunds = cursor.fetchall()
    conn.close()
    return refunds

def update_refund_status(refund_id, status):
    """تحديث حالة طلب الاسترداد"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE refunds SET status = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    ''', (status, refund_id))
    conn.commit()
    conn.close()

def get_refund(refund_id):
    """جلب طلب استرداد بواسطة ID"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM refunds WHERE id = ?', (refund_id,))
    refund = cursor.fetchone()
    conn.close()
    return refund

# ========== ADMINS ==========
def add_admin(user_id, username, role='admin', permissions=None):
    conn = get_connection()
    cursor = conn.cursor()
    if permissions is None:
        permissions = {'can_confirm_orders': 0, 'can_cancel_orders': 0, 'can_view_stats': 1,
                       'can_manage_admins': 0, 'can_broadcast': 0, 'can_edit_services': 0}
    cursor.execute('''
        INSERT OR REPLACE INTO admins
        (user_id, username, role, can_confirm_orders, can_cancel_orders, can_view_stats, can_manage_admins, can_broadcast, can_edit_services)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (user_id, username, role,
          permissions.get('can_confirm_orders', 0),
          permissions.get('can_cancel_orders', 0),
          permissions.get('can_view_stats', 1),
          permissions.get('can_manage_admins', 0),
          permissions.get('can_broadcast', 0),
          permissions.get('can_edit_services', 0)))
    conn.commit()
    conn.close()

def get_admin(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM admins WHERE user_id = ?', (user_id,))
    admin = cursor.fetchone()
    conn.close()
    return admin

def get_all_admins():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT user_id, username, role FROM admins')
    admins = cursor.fetchall()
    conn.close()
    return admins

def remove_admin(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM admins WHERE user_id = ?', (user_id,))
    conn.commit()
    conn.close()

def update_admin_permissions(user_id, permissions):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE admins SET
            can_confirm_orders=?, can_cancel_orders=?, can_view_stats=?,
            can_manage_admins=?, can_broadcast=?, can_edit_services=?
        WHERE user_id=?
    ''', (
        permissions.get('can_confirm_orders', 0),
        permissions.get('can_cancel_orders', 0),
        permissions.get('can_view_stats', 1),
        permissions.get('can_manage_admins', 0),
        permissions.get('can_broadcast', 0),
        permissions.get('can_edit_services', 0),
        user_id
    ))
    conn.commit()
    conn.close()

def is_admin(user_id):
    return get_admin(user_id) is not None

# ========== INIT ==========
init_db()
