import sqlite3
import os

DATABASE = os.path.join(os.path.dirname(__file__), '..', 'database', 'canteen.db')

def init_database():
    # 创建数据库目录
    db_dir = os.path.dirname(DATABASE)
    if not os.path.exists(db_dir):
        os.makedirs(db_dir)

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    # 学生表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            password TEXT NOT NULL,
            phone TEXT,
            avatar TEXT,
            status TEXT DEFAULT 'pending',
            balance REAL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 为已存在的表添加avatar列（如果不存在）
    try:
        cursor.execute('ALTER TABLE students ADD COLUMN avatar TEXT')
    except:
        pass

    # 管理员表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'admin',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 餐种表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS meals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            group_name TEXT NOT NULL,
            price REAL NOT NULL,
            description TEXT,
            image TEXT,
            stock INTEGER DEFAULT 100,
            rating REAL DEFAULT 0,
            rating_count INTEGER DEFAULT 0,
            available INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 订单表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            meal_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            total_price REAL NOT NULL,
            status TEXT DEFAULT 'completed',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 评价表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ratings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            meal_id INTEGER NOT NULL,
            rating INTEGER NOT NULL,
            comment TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 交易记录表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            type TEXT NOT NULL,
            amount REAL NOT NULL,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 充值申请表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS recharges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            student_name TEXT NOT NULL,
            amount REAL NOT NULL,
            method TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            approved_at TIMESTAMP
        )
    ''')

    # 创建默认管理员账户
    cursor.execute("INSERT OR IGNORE INTO admins (username, password, role) VALUES ('admin', 'admin123', 'admin')")

    # 插入初始餐种数据
    initial_meals = [
        ('红烧肉', '荤菜组', 15.0, '经典红烧肉，肥而不腻', 50),
        ('糖醋排骨', '荤菜组', 18.0, '酸甜可口', 40),
        ('宫保鸡丁', '荤菜组', 14.0, '香辣开胃', 45),
        ('清蒸鱼', '荤菜组', 20.0, '鲜嫩美味', 30),
        ('回锅肉', '荤菜组', 16.0, '川味经典', 35),
        ('西红柿炒蛋', '素菜组', 8.0, '家常必备', 80),
        ('炒青菜', '素菜组', 6.0, '新鲜蔬菜', 100),
        ('麻婆豆腐', '素菜组', 10.0, '麻辣鲜香', 60),
        ('酸辣土豆丝', '素菜组', 7.0, '爽口开胃', 90),
        ('凉拌黄瓜', '素菜组', 5.0, '清脆爽口', 70),
        ('牛肉面', '面食组', 12.0, '汤鲜面劲', 50),
        ('刀削面', '面食组', 11.0, '手工削面', 45),
        ('饺子', '面食组', 10.0, '皮薄馅大', 60),
        ('包子', '面食组', 3.0, '鲜肉包子', 100),
        ('馒头', '面食组', 2.0, '白白胖胖', 80),
        ('紫菜蛋花汤', '汤类', 5.0, '清淡鲜美', 100),
        ('西红柿鸡蛋汤', '汤类', 5.0, '营养丰富', 100),
    ]

    cursor.execute('SELECT COUNT(*) FROM meals')
    if cursor.fetchone()[0] == 0:
        cursor.executemany('''
            INSERT INTO meals (name, group_name, price, description, stock)
            VALUES (?, ?, ?, ?, ?)
        ''', initial_meals)

    # 创建测试学生账户
    cursor.execute("INSERT OR IGNORE INTO students (student_id, name, password, status, balance) VALUES ('2024001', '张三', '123456', 'active', 100)")

    conn.commit()
    conn.close()

    print('数据库初始化完成！')

if __name__ == '__main__':
    init_database()
