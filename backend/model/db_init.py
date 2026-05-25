import sqlite3
import os
import json
import hashlib

DB_PATH = os.path.join(os.path.dirname(__file__), "../ai_chat.db")

def md5Password(password, salt, times):
    result = password + salt
    for _ in range(times):
        result = hashlib.md5(result.encode('utf-8')).hexdigest()
    return result

def init_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 用户表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user (
        uid INTEGER PRIMARY KEY AUTOINCREMENT,
        phone VARCHAR(20) NOT NULL UNIQUE,
        password VARCHAR(64) NOT NULL,
        salt VARCHAR(20) NOT NULL,
        nickname VARCHAR(50),
        role VARCHAR(20) DEFAULT 'user',
        avatar VARCHAR(255),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 大模型表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS llm_model (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name VARCHAR(100) NOT NULL,
        api_key VARCHAR(255),
        base_url VARCHAR(255),
        model_name VARCHAR(100),
        status VARCHAR(20) DEFAULT 'online',
        quota_total INTEGER DEFAULT 10000,
        quota_used INTEGER DEFAULT 0,
        support_function_call BOOLEAN DEFAULT 0,
        support_digital_employee BOOLEAN DEFAULT 1,
        config TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 数字员工表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS digital_employee (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name VARCHAR(100) NOT NULL,
        type VARCHAR(50) NOT NULL,
        description TEXT,
        prompt TEXT,
        llm_model_ids TEXT DEFAULT '[]',
        avatar VARCHAR(255),
        status VARCHAR(20) DEFAULT 'active',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 数字员工提示词版本表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS de_prompt_version (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        de_id INTEGER NOT NULL,
        version VARCHAR(20) NOT NULL,
        prompt TEXT NOT NULL,
        is_active BOOLEAN DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (de_id) REFERENCES digital_employee(id) ON DELETE CASCADE
    );
    """)

    # Function配置表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS function_call (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name VARCHAR(100) NOT NULL,
        type VARCHAR(50) NOT NULL,
        description TEXT,
        parameters TEXT,
        config TEXT,
        llm_model_ids TEXT DEFAULT '[]',
        enabled BOOLEAN DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 数字员工与Function关联表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS de_function_rel (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        de_id INTEGER NOT NULL,
        function_id INTEGER NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (de_id) REFERENCES digital_employee(id) ON DELETE CASCADE,
        FOREIGN KEY (function_id) REFERENCES function_call(id) ON DELETE CASCADE
    );
    """)

    # 聊天会话表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chat_session (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        type VARCHAR(20) NOT NULL,
        name VARCHAR(100),
        created_by INTEGER NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (created_by) REFERENCES user(uid) ON DELETE CASCADE
    );
    """)

    # 会话成员表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS session_member (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id INTEGER NOT NULL,
        user_id INTEGER,
        de_id INTEGER,
        role VARCHAR(20) DEFAULT 'member',
        joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (session_id) REFERENCES chat_session(id) ON DELETE CASCADE,
        FOREIGN KEY (user_id) REFERENCES user(uid) ON DELETE CASCADE,
        FOREIGN KEY (de_id) REFERENCES digital_employee(id) ON DELETE CASCADE
    );
    """)

    # 消息表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS message (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id INTEGER NOT NULL,
        sender_id INTEGER,
        sender_de_id INTEGER,
        content TEXT NOT NULL,
        content_type VARCHAR(20) DEFAULT 'text',
        is_edited BOOLEAN DEFAULT 0,
        is_deleted BOOLEAN DEFAULT 0,
        reply_to INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (session_id) REFERENCES chat_session(id) ON DELETE CASCADE,
        FOREIGN KEY (sender_id) REFERENCES user(uid) ON DELETE CASCADE,
        FOREIGN KEY (sender_de_id) REFERENCES digital_employee(id) ON DELETE CASCADE,
        FOREIGN KEY (reply_to) REFERENCES message(id) ON DELETE SET NULL
    );
    """)

    # 爬虫源配置表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS spider_source (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name VARCHAR(100) NOT NULL,
        target_url VARCHAR(500) NOT NULL,
        headers TEXT,
        parse_rules TEXT,
        enabled BOOLEAN DEFAULT 1,
        version VARCHAR(20) DEFAULT '1.0',
        created_by INTEGER NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (created_by) REFERENCES user(uid) ON DELETE CASCADE
    );
    """)

    # 采集任务表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS crawl_task (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        keyword VARCHAR(200),
        spider_source_id INTEGER NOT NULL,
        depth INTEGER DEFAULT 1,
        max_count INTEGER DEFAULT 10,
        timeout INTEGER DEFAULT 300,
        status VARCHAR(20) DEFAULT 'queued',
        progress INTEGER DEFAULT 0,
        result_count INTEGER DEFAULT 0,
        error_message TEXT,
        created_by INTEGER NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        completed_at TIMESTAMP,
        FOREIGN KEY (spider_source_id) REFERENCES spider_source(id) ON DELETE CASCADE,
        FOREIGN KEY (created_by) REFERENCES user(uid) ON DELETE CASCADE
    );
    """)

    # 新闻信息表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS news_info (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title VARCHAR(500) NOT NULL,
        content TEXT,
        raw_content TEXT,
        source_url VARCHAR(500),
        crawl_task_id INTEGER,
        spider_source_id INTEGER,
        crawl_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (crawl_task_id) REFERENCES crawl_task(id) ON DELETE CASCADE,
        FOREIGN KEY (spider_source_id) REFERENCES spider_source(id) ON DELETE CASCADE
    );
    """)

    # 爬虫源版本表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS spider_source_version (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source_id INTEGER NOT NULL,
        version VARCHAR(20) NOT NULL,
        headers TEXT,
        parse_rules TEXT,
        is_active INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (source_id) REFERENCES spider_source(id) ON DELETE CASCADE
    );
    """)

    # AI分析会话表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS ai_analysis_session (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        context TEXT DEFAULT '[]',
        title VARCHAR(200),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES user(uid) ON DELETE CASCADE
    );
    """)

    # Function调用日志表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS function_call_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        function_id INTEGER NOT NULL,
        user_id INTEGER,
        input_params TEXT,
        output_result TEXT,
        status VARCHAR(20) DEFAULT 'success',
        error_message TEXT,
        execution_time INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (function_id) REFERENCES function_call(id) ON DELETE CASCADE,
        FOREIGN KEY (user_id) REFERENCES user(uid) ON DELETE CASCADE
    );
    """)

    # 好友关系表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS friend_relation (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        friend_id INTEGER NOT NULL,
        status VARCHAR(20) DEFAULT 'accepted',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES user(uid) ON DELETE CASCADE,
        FOREIGN KEY (friend_id) REFERENCES user(uid) ON DELETE CASCADE,
        UNIQUE(user_id, friend_id)
    );
    """)

    # 大模型调用日志表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS llm_call_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        model_id INTEGER NOT NULL,
        user_id INTEGER,
        de_id INTEGER,
        prompt TEXT,
        response TEXT,
        token_count INTEGER,
        status VARCHAR(20) DEFAULT 'success',
        error_message TEXT,
        execution_time INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (model_id) REFERENCES llm_model(id) ON DELETE CASCADE,
        FOREIGN KEY (user_id) REFERENCES user(uid) ON DELETE CASCADE,
        FOREIGN KEY (de_id) REFERENCES digital_employee(id) ON DELETE CASCADE
    );
    """)

    # 插入测试管理员账号
    salt = "ai2026"
    pwd_encrypted = md5Password("123456", salt, 10)
    cursor.execute("""
        INSERT OR IGNORE INTO user (phone, password, salt, nickname, role)
        VALUES (?, ?, ?, ?, ?)
    """, ("13800138000", pwd_encrypted, salt, "系统管理员", "admin"))

    # 插入测试普通用户
    cursor.execute("""
        INSERT OR IGNORE INTO user (phone, password, salt, nickname, role)
        VALUES (?, ?, ?, ?, ?)
    """, ("13800138001", pwd_encrypted, salt, "测试用户", "user"))

    # 插入默认数字员工
    de_prompts = {
        "weather": "你是一个天气查询助手，擅长查询实时天气信息。当用户询问天气时，调用天气查询工具获取数据。",
        "dujitang": "你是一个毒鸡汤助手，擅长生成幽默讽刺的毒鸡汤文案。调用毒鸡汤API获取内容。",
        "hotsearch": "你是百度热搜助手，擅长获取最新的百度热搜排行榜信息。",
        "random": "你是一个随机数生成助手，擅长生成随机数。"
    }

    de_list = [
        ("天气查询助手", "weather", "提供天气查询服务", de_prompts["weather"]),
        ("毒鸡汤助手", "dujitang", "提供幽默毒鸡汤内容", de_prompts["dujitang"]),
        ("百度热搜助手", "hotsearch", "提供百度热搜榜单", de_prompts["hotsearch"]),
        ("随机数生成器", "random", "生成随机数", de_prompts["random"])
    ]

    for name, type_, desc, prompt in de_list:
        cursor.execute("""
            INSERT OR IGNORE INTO digital_employee (name, type, description, prompt)
            VALUES (?, ?, ?, ?)
        """, (name, type_, desc, prompt))

    # 创建销售示例数据表
    # 产品表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS product (
        product_id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_name VARCHAR(100) NOT NULL,
        category VARCHAR(50),
        unit_price DECIMAL(10, 2) NOT NULL,
        stock_quantity INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 客户表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customer (
        customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_name VARCHAR(100) NOT NULL,
        gender VARCHAR(10),
        age INTEGER,
        phone VARCHAR(20),
        email VARCHAR(100),
        address VARCHAR(255),
        region VARCHAR(50),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 销售订单表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sales_order (
        order_id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_no VARCHAR(50) NOT NULL UNIQUE,
        customer_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL,
        unit_price DECIMAL(10, 2) NOT NULL,
        total_amount DECIMAL(10, 2) NOT NULL,
        order_date DATE NOT NULL,
        sales_person VARCHAR(100),
        region VARCHAR(50),
        status VARCHAR(20) DEFAULT '已完成',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (customer_id) REFERENCES customer(customer_id),
        FOREIGN KEY (product_id) REFERENCES product(product_id)
    );
    """)

    # 插入示例产品数据
    products = [
        ("iPhone 15 Pro", "手机", 8999.00, 500),
        ("MacBook Pro 14", "电脑", 15999.00, 200),
        ("AirPods Pro 2", "配件", 1899.00, 1000),
        ("iPad Air", "平板", 4799.00, 300),
        ("Apple Watch S9", "手表", 3299.00, 400),
        ("小米14 Ultra", "手机", 5999.00, 600),
        ("华为Mate 60 Pro", "手机", 6999.00, 450),
        ("戴森吸尘器V15", "家电", 5499.00, 150),
        ("索尼PS5", "游戏机", 3999.00, 200),
        ("Switch OLED", "游戏机", 2499.00, 350)
    ]
    for name, cat, price, stock in products:
        cursor.execute("""
            INSERT OR IGNORE INTO product (product_name, category, unit_price, stock_quantity)
            VALUES (?, ?, ?, ?)
        """, (name, cat, price, stock))

    # 插入示例客户数据
    customers = [
        ("张三", "男", 28, "13800001001", "zhangsan@example.com", "北京市朝阳区", "华北"),
        ("李四", "女", 35, "13800001002", "lisi@example.com", "上海市浦东新区", "华东"),
        ("王五", "男", 42, "13800001003", "wangwu@example.com", "广州市天河区", "华南"),
        ("赵六", "女", 31, "13800001004", "zhaoliu@example.com", "深圳市南山区", "华南"),
        ("钱七", "男", 26, "13800001005", "qianqi@example.com", "杭州市西湖区", "华东"),
        ("孙八", "女", 38, "13800001006", "sunba@example.com", "成都市高新区", "西南"),
        ("周九", "男", 45, "13800001007", "zhoujiu@example.com", "武汉市洪山区", "华中"),
        ("吴十", "女", 29, "13800001008", "wushi@example.com", "西安市雁塔区", "西北"),
        ("郑十一", "男", 33, "13800001009", "zhengshiyi@example.com", "南京市鼓楼区", "华东"),
        ("冯十二", "女", 40, "13800001010", "fengshier@example.com", "重庆市渝北区", "西南")
    ]
    for name, gender, age, phone, email, address, region in customers:
        cursor.execute("""
            INSERT OR IGNORE INTO customer (customer_name, gender, age, phone, email, address, region)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (name, gender, age, phone, email, address, region))

    # 插入示例销售订单数据（过去30天的数据）
    import random
    from datetime import datetime, timedelta

    base_date = datetime.now()
    order_statuses = ['已完成', '处理中', '已发货', '已取消']

    # 生成100条订单数据
    for i in range(100):
        days_ago = random.randint(0, 30)
        order_date = (base_date - timedelta(days=days_ago)).strftime('%Y-%m-%d')
        customer_id = random.randint(1, 10)
        product_id = random.randint(1, 10)
        quantity = random.randint(1, 10)

        # 获取单价
        cursor.execute("SELECT unit_price FROM product WHERE product_id = ?", (product_id,))
        result = cursor.fetchone()
        if result:
            unit_price = result[0]
            total_amount = quantity * unit_price

            order_no = f"ORD{base_date.strftime('%Y%m%d')}{str(i+1).zfill(4)}"
            sales_persons = ["小明", "小红", "小刚", "小丽", "小华"]
            sales_person = random.choice(sales_persons)
            regions = ["华北", "华东", "华南", "华中", "西南", "西北"]
            region = random.choice(regions)
            status = random.choice(order_statuses)

            cursor.execute("""
                INSERT INTO sales_order (order_no, customer_id, product_id, quantity, unit_price, total_amount, order_date, sales_person, region, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (order_no, customer_id, product_id, quantity, unit_price, total_amount, order_date, sales_person, region, status))

    conn.commit()
    cursor.close()
    conn.close()
    print(f"[OK] 数据库初始化完成！数据库文件：{DB_PATH}")
    print("[OK] 测试账号：13800138000 / 123456（管理员）")
    print("[OK] 测试账号：13800138001 / 123456（普通用户）")
    print("[OK] 示例数据表：product, customer, sales_order")

def migrate_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    migrations = [
        "ALTER TABLE crawl_task ADD COLUMN is_paused INTEGER DEFAULT 0",
        "ALTER TABLE news_info ADD COLUMN retention_days INTEGER DEFAULT 0",
    ]

    for sql in migrations:
        try:
            cursor.execute(sql)
        except sqlite3.OperationalError:
            pass

    conn.commit()
    cursor.close()
    conn.close()
    print("[OK] 数据库迁移完成！")

if __name__ == '__main__':
    init_database()
    migrate_database()