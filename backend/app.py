from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from datetime import datetime, timedelta
import sqlite3
import os
import uuid
from init_db import init_database

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), '..', 'uploads')
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

DATABASE = os.path.join(os.path.dirname(__file__), '..', 'database', 'canteen.db')

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def dict_from_row(row):
    return dict(row) if row else None

# ==================== 认证相关 ====================

@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.json
    student_id = data.get('student_id')
    name = data.get('name')
    password = data.get('password')
    phone = data.get('phone', '')

    if not all([student_id, name, password]):
        return jsonify({'success': False, 'message': '学号、姓名和密码不能为空'})

    conn = get_db()
    cursor = conn.cursor()

    # 检查学号是否已存在
    cursor.execute('SELECT id FROM students WHERE student_id = ?', (student_id,))
    if cursor.fetchone():
        conn.close()
        return jsonify({'success': False, 'message': '该学号已注册'})

    # 创建学生账户（待审核状态）
    cursor.execute(
        'INSERT INTO students (student_id, name, password, phone, status, balance) VALUES (?, ?, ?, ?, ?, ?)',
        (student_id, name, password, phone, 'pending', 0)
    )
    conn.commit()
    conn.close()

    return jsonify({'success': True, 'message': '注册成功，请等待管理员审核'})

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.json
    student_id = data.get('student_id')
    username = data.get('username')
    password = data.get('password')
    user_type = data.get('user_type', 'student')  # student or admin

    conn = get_db()
    cursor = conn.cursor()

    if user_type == 'admin':
        cursor.execute('SELECT id, username, role FROM admins WHERE username = ? AND password = ?',
                       (username or student_id, password))
    else:
        cursor.execute('SELECT id, student_id, name, status FROM students WHERE student_id = ? AND password = ?',
                       (student_id, password))

    user = cursor.fetchone()
    conn.close()

    if not user:
        return jsonify({'success': False, 'message': '学号或密码错误'})

    if user_type != 'admin' and user['status'] == 'pending':
        return jsonify({'success': False, 'message': '账户待审核，请联系管理员'})

    return jsonify({
        'success': True,
        'user': dict_from_row(user),
        'user_type': user_type
    })

# ==================== 学生信息 ====================

@app.route('/api/student/profile', methods=['GET'])
def get_profile():
    student_id = request.args.get('student_id')
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT s.*, SUM(CASE WHEN t.type = 'consume' THEN -t.amount ELSE t.amount END) as balance
        FROM students s
        LEFT JOIN transactions t ON s.student_id = t.student_id
        WHERE s.student_id = ?
        GROUP BY s.id
    ''', (student_id,))

    student = cursor.fetchone()
    conn.close()

    if not student:
        return jsonify({'success': False, 'message': '学生不存在'})

    return jsonify({'success': True, 'student': dict_from_row(student)})

@app.route('/api/upload', methods=['POST'])
def upload_image():
    if 'file' not in request.files:
        return jsonify({'success': False, 'message': '没有上传文件'})
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'success': False, 'message': '文件名不能为空'})
    
    allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    if '.' in file.filename and file.filename.rsplit('.', 1)[1].lower() not in allowed_extensions:
        return jsonify({'success': False, 'message': '只支持图片格式'})
    
    ext = file.filename.rsplit('.', 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(file_path)
    
    return jsonify({'success': True, 'url': f'/uploads/{filename}'})

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/api/student/history', methods=['GET'])
def get_order_history():
    student_id = request.args.get('student_id')
    limit = int(request.args.get('limit', 50))

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT o.*, m.name as meal_name, m.group_name, m.price, m.image
        FROM orders o
        JOIN meals m ON o.meal_id = m.id
        WHERE o.student_id = ?
        ORDER BY o.created_at DESC
        LIMIT ?
    ''', (student_id, limit))

    orders = [dict_from_row(row) for row in cursor.fetchall()]
    conn.close()

    return jsonify({'success': True, 'orders': orders})


@app.route('/api/student/profile', methods=['PUT'])
def update_profile():
    student_id = request.json.get('student_id')
    phone = request.json.get('phone')
    avatar = request.json.get('avatar')

    conn = get_db()
    cursor = conn.cursor()

    if phone is not None:
        cursor.execute('UPDATE students SET phone = ? WHERE student_id = ?', (phone, student_id))
    if avatar is not None:
        cursor.execute('UPDATE students SET avatar = ? WHERE student_id = ?', (avatar, student_id))

    conn.commit()
    conn.close()

    return jsonify({'success': True, 'message': '信息更新成功'})

# ==================== 餐种管理 ====================

@app.route('/api/meals', methods=['GET'])
def get_meals():
    group_name = request.args.get('group')

    conn = get_db()
    cursor = conn.cursor()

    if group_name:
        cursor.execute('SELECT * FROM meals WHERE group_name = ? AND available = 1', (group_name,))
    else:
        cursor.execute('SELECT * FROM meals WHERE available = 1')

    meals = [dict_from_row(row) for row in cursor.fetchall()]
    conn.close()

    return jsonify({'success': True, 'meals': meals})

@app.route('/api/meals/groups', methods=['GET'])
def get_meal_groups():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('SELECT DISTINCT group_name FROM meals WHERE available = 1')
    groups = [row['group_name'] for row in cursor.fetchall()]
    conn.close()

    return jsonify({'success': True, 'groups': groups})

@app.route('/api/meals', methods=['POST'])
def add_meal():
    data = request.json

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO meals (name, group_name, price, description, image, stock, rating, rating_count, available)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        data['name'], data['group_name'], data['price'],
        data.get('description', ''), data.get('image', ''),
        data.get('stock', 100), 0, 0, 1
    ))

    meal_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return jsonify({'success': True, 'meal_id': meal_id})

@app.route('/api/meals/<int:meal_id>', methods=['PUT'])
def update_meal(meal_id):
    data = request.json

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('''
        UPDATE meals SET name=?, group_name=?, price=?, description=?, image=?, stock=?, available=?
        WHERE id=?
    ''', (
        data['name'], data['group_name'], data['price'],
        data.get('description', ''), data.get('image', ''),
        data.get('stock', 100), data.get('available', 1), meal_id
    ))

    conn.commit()
    conn.close()

    return jsonify({'success': True})

@app.route('/api/meals/<int:meal_id>', methods=['DELETE'])
def delete_meal(meal_id):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('UPDATE meals SET available = 0 WHERE id = ?', (meal_id,))
    conn.commit()
    conn.close()

    return jsonify({'success': True})

# ==================== 订单管理 ====================

@app.route('/api/orders', methods=['POST'])
def create_order():
    data = request.json
    student_id = data.get('student_id')
    items = data.get('items')  # [{meal_id, quantity}]

    if not student_id or not items:
        return jsonify({'success': False, 'message': '订单信息不完整'})

    conn = get_db()
    cursor = conn.cursor()

    # 检查余额
    cursor.execute('SELECT balance FROM students WHERE student_id = ?', (student_id,))
    student = cursor.fetchone()
    if not student:
        conn.close()
        return jsonify({'success': False, 'message': '学生不存在'})

    # 计算总价
    total_price = 0
    for item in items:
        cursor.execute('SELECT price, stock FROM meals WHERE id = ? AND available = 1', (item['meal_id'],))
        meal = cursor.fetchone()
        if not meal:
            conn.close()
            return jsonify({'success': False, 'message': f'菜品不存在'})
        if meal['stock'] < item['quantity']:
            conn.close()
            return jsonify({'success': False, 'message': f'菜品库存不足'})
        total_price += meal['price'] * item['quantity']

    if student['balance'] < total_price:
        conn.close()
        return jsonify({'success': False, 'message': '余额不足'})

    # 创建订单
    try:
        for item in items:
            cursor.execute('''
                INSERT INTO orders (student_id, meal_id, quantity, total_price, status)
                VALUES (?, ?, ?, ?, ?)
            ''', (student_id, item['meal_id'], item['quantity'], total_price, 'completed'))

            # 扣减库存
            cursor.execute('UPDATE meals SET stock = stock - ? WHERE id = ?',
                          (item['quantity'], item['meal_id']))

        # 扣减余额
        cursor.execute('UPDATE students SET balance = balance - ? WHERE student_id = ?',
                      (total_price, student_id))

        # 记录交易
        cursor.execute('''
            INSERT INTO transactions (student_id, type, amount, description)
            VALUES (?, 'consume', ?, ?)
        ''', (student_id, total_price, f'订餐消费'))

        conn.commit()
    except Exception as e:
        conn.rollback()
        conn.close()
        return jsonify({'success': False, 'message': str(e)})

    conn.close()
    return jsonify({'success': True, 'total_price': total_price})

# ==================== 评价系统 ====================

@app.route('/api/ratings', methods=['POST'])
def add_rating():
    data = request.json
    order_id = data.get('order_id')
    meal_id = data.get('meal_id')
    rating = data.get('rating')
    comment = data.get('comment', '')

    conn = get_db()
    cursor = conn.cursor()

    # 检查是否已评价
    cursor.execute('SELECT id FROM ratings WHERE order_id = ? AND meal_id = ?', (order_id, meal_id))
    if cursor.fetchone():
        conn.close()
        return jsonify({'success': False, 'message': '您已评价过此菜品'})

    # 添加评价
    cursor.execute('''
        INSERT INTO ratings (order_id, meal_id, rating, comment, created_at)
        VALUES (?, ?, ?, ?, datetime('now', 'localtime'))
    ''', (order_id, meal_id, rating, comment))

    # 更新菜品评分
    cursor.execute('''
        SELECT AVG(rating) as avg_rating, COUNT(*) as count FROM ratings WHERE meal_id = ?
    ''', (meal_id,))
    stats = cursor.fetchone()

    cursor.execute('UPDATE meals SET rating = ?, rating_count = ? WHERE id = ?',
                  (stats['avg_rating'], stats['count'], meal_id))

    conn.commit()
    conn.close()

    return jsonify({'success': True})

@app.route('/api/meals/<int:meal_id>/ratings', methods=['GET'])
def get_meal_ratings(meal_id):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT r.*, s.name as student_name
        FROM ratings r
        JOIN students s ON r.order_id IN (SELECT id FROM orders WHERE student_id = s.student_id)
        WHERE r.meal_id = ?
        ORDER BY r.created_at DESC
    ''', (meal_id,))

    ratings = [dict_from_row(row) for row in cursor.fetchall()]
    conn.close()

    return jsonify({'success': True, 'ratings': ratings})

@app.route('/api/admin/ratings', methods=['GET'])
def get_all_ratings():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT r.*, m.name as meal_name, s.name as student_name
        FROM ratings r
        JOIN meals m ON r.meal_id = m.id
        JOIN orders o ON r.order_id = o.id
        JOIN students s ON o.student_id = s.student_id
        ORDER BY r.created_at DESC
    ''')

    ratings = [dict_from_row(row) for row in cursor.fetchall()]
    conn.close()

    return jsonify({'success': True, 'ratings': ratings})

# ==================== 管理员功能 ====================

@app.route('/api/admin/students', methods=['GET'])
def get_students():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM students ORDER BY created_at DESC')
    students = [dict_from_row(row) for row in cursor.fetchall()]
    conn.close()

    return jsonify({'success': True, 'students': students})

@app.route('/api/admin/students/<int:student_id>/approve', methods=['POST'])
def approve_student(student_id):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("UPDATE students SET status = 'active' WHERE id = ?", (student_id,))
    conn.commit()
    conn.close()

    return jsonify({'success': True})

@app.route('/api/admin/students/<int:student_id>/reject', methods=['POST'])
def reject_student(student_id):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("UPDATE students SET status = 'rejected' WHERE id = ?", (student_id,))
    conn.commit()
    conn.close()

    return jsonify({'success': True})

@app.route('/api/admin/students/<int:student_id>', methods=['DELETE'])
def delete_student(student_id):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))
    conn.commit()
    conn.close()

    return jsonify({'success': True})

@app.route('/api/admin/balance', methods=['POST'])
def recharge_balance():
    data = request.json
    student_id = data.get('student_id')
    amount = data.get('amount')

    if amount <= 0:
        return jsonify({'success': False, 'message': '充值金额必须大于0'})

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('UPDATE students SET balance = balance + ? WHERE student_id = ?',
                  (amount, student_id))

    cursor.execute('''
        INSERT INTO transactions (student_id, type, amount, description)
        VALUES (?, 'recharge', ?, '管理员充值')
    ''', (student_id, amount))

    conn.commit()
    conn.close()

    return jsonify({'success': True})

# ==================== 学生充值 ====================

@app.route('/api/student/recharge', methods=['POST'])
def apply_recharge():
    data = request.json
    student_id = data.get('student_id')
    amount = data.get('amount')
    method = data.get('method', 'wechat')

    if not student_id or not amount or amount <= 0:
        return jsonify({'success': False, 'message': '充值信息不完整'})

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('SELECT id, name FROM students WHERE student_id = ? AND status = ?',
                  (student_id, 'active'))
    student = cursor.fetchone()

    if not student:
        conn.close()
        return jsonify({'success': False, 'message': '学生不存在或未激活'})

    student_name = student['name'] if isinstance(student, dict) else student[1]

    cursor.execute('''
        INSERT INTO recharges (student_id, student_name, amount, method, status, created_at)
        VALUES (?, ?, ?, ?, ?, datetime('now', 'localtime'))
    ''', (student_id, student_name, amount, method, 'pending'))

    conn.commit()
    conn.close()

    return jsonify({'success': True, 'message': '充值申请已提交，等待审核'})

@app.route('/api/student/recharges', methods=['GET'])
def get_recharge_history():
    student_id = request.args.get('student_id')

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM recharges WHERE student_id = ? ORDER BY created_at DESC',
                  (student_id,))
    recharges = [dict_from_row(row) for row in cursor.fetchall()]
    conn.close()

    return jsonify({'success': True, 'recharges': recharges})

# ==================== 充值审核 ====================

@app.route('/api/admin/recharges', methods=['GET'])
def get_recharge_applications():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT r.*, s.name as student_name
        FROM recharges r
        JOIN students s ON r.student_id = s.student_id
        WHERE r.status = 'pending'
        ORDER BY r.created_at DESC
    ''')
    recharges = [dict_from_row(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify({'success': True, 'recharges': recharges})

@app.route('/api/admin/recharges/<int:recharge_id>/approve', methods=['POST'])
def approve_recharge(recharge_id):
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT student_id, amount FROM recharges WHERE id = ? AND status = ?',
                  (recharge_id, 'pending'))
    recharge = cursor.fetchone()
    
    if not recharge:
        conn.close()
        return jsonify({'success': False, 'message': '充值申请不存在或已处理'})
    
    cursor.execute('UPDATE students SET balance = balance + ? WHERE student_id = ?',
                  (recharge['amount'], recharge['student_id']))
    
    cursor.execute('''
        INSERT INTO transactions (student_id, type, amount, description)
        VALUES (?, 'recharge', ?, '自助充值')
    ''', (recharge['student_id'], recharge['amount']))
    
    cursor.execute('UPDATE recharges SET status = ? WHERE id = ?', ('approved', recharge_id))
    
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/admin/recharges/<int:recharge_id>/reject', methods=['POST'])
def reject_recharge(recharge_id):
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('UPDATE recharges SET status = ? WHERE id = ? AND status = ?',
                  ('rejected', recharge_id, 'pending'))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

@app.route('/api/admin/recharges/<int:recharge_id>', methods=['DELETE'])
def delete_recharge(recharge_id):
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('DELETE FROM recharges WHERE id = ?', (recharge_id,))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

# ==================== 统计功能 ====================

@app.route('/api/stats/daily', methods=['GET'])
def daily_stats():
    date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))

    conn = get_db()
    cursor = conn.cursor()

    # 日销量统计
    cursor.execute('''
        SELECT m.name, m.group_name, SUM(o.quantity) as total_quantity, SUM(o.total_price) as total_amount
        FROM orders o
        JOIN meals m ON o.meal_id = m.id
        WHERE DATE(o.created_at) = ?
        GROUP BY o.meal_id
    ''', (date,))

    sales = [dict_from_row(row) for row in cursor.fetchall()]

    # 日收入统计
    cursor.execute('''
        SELECT SUM(total_price) as total_income, COUNT(*) as order_count
        FROM orders
        WHERE DATE(created_at) = ?
    ''', (date,))

    income = dict_from_row(cursor.fetchone())

    # 日充值统计
    cursor.execute('''
        SELECT SUM(amount) as total_recharge
        FROM transactions
        WHERE type = 'recharge' AND DATE(created_at) = ?
    ''', (date,))

    recharge = dict_from_row(cursor.fetchone())
    conn.close()

    return jsonify({
        'success': True,
        'sales': sales,
        'income': income['total_income'] or 0,
        'order_count': income['order_count'] or 0,
        'recharge': recharge['total_recharge'] or 0
    })

@app.route('/api/stats/monthly', methods=['GET'])
def monthly_stats():
    year = int(request.args.get('year', datetime.now().year))
    month = int(request.args.get('month', datetime.now().month))

    conn = get_db()
    cursor = conn.cursor()

    start_date = f'{year}-{month:02d}-01'
    if month == 12:
        end_date = f'{year+1}-01-01'
    else:
        end_date = f'{year}-{month+1:02d}-01'

    cursor.execute('''
        SELECT m.name, m.group_name, SUM(o.quantity) as total_quantity, SUM(o.total_price) as total_amount
        FROM orders o
        JOIN meals m ON o.meal_id = m.id
        WHERE o.created_at >= ? AND o.created_at < ?
        GROUP BY o.meal_id
        ORDER BY total_amount DESC
    ''', (start_date, end_date))

    sales = [dict_from_row(row) for row in cursor.fetchall()]

    cursor.execute('''
        SELECT SUM(total_price) as total_income, COUNT(*) as order_count
        FROM orders
        WHERE created_at >= ? AND created_at < ?
    ''', (start_date, end_date))

    income = dict_from_row(cursor.fetchone())
    conn.close()

    return jsonify({
        'success': True,
        'sales': sales,
        'income': income['total_income'] or 0,
        'order_count': income['order_count'] or 0
    })

@app.route('/api/stats/meal', methods=['GET'])
def meal_stats():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT m.id, m.name, m.group_name, m.price, m.stock, m.rating, m.rating_count,
               SUM(o.quantity) as sold_count, SUM(o.total_price) as total_amount
        FROM meals m
        LEFT JOIN orders o ON m.id = o.meal_id
        WHERE m.available = 1
        GROUP BY m.id
        ORDER BY total_amount DESC
    ''')

    meals = [dict_from_row(row) for row in cursor.fetchall()]
    conn.close()

    return jsonify({'success': True, 'meals': meals})

if __name__ == '__main__':
    init_database()
    app.run(debug=True, port=5000)
