import sqlite3
import os
from conf.util import MD5Util

# 数据库文件路径（和项目保持一致）
DB_PATH = os.path.join(os.path.dirname(__file__), "retail.db")

def init_database():
    """
    初始化数据库：创建表 + 插入测试数据
    学生只需要运行一次这个文件即可
    """
    # 1. 连接SQLite（不存在则自动创建数据库文件）
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # ====================== 1. 创建用户表 ======================
    print("正在创建 user 表...")
    create_user_table = """
    CREATE TABLE IF NOT EXISTS user (
        uid INTEGER PRIMARY KEY AUTOINCREMENT,
        phone VARCHAR(20) NOT NULL UNIQUE,
        password VARCHAR(64) NOT NULL,
        salt VARCHAR(20) NOT NULL,
        nickname VARCHAR(50)
    );
    """
    cursor.execute(create_user_table)

    # ====================== 2. 创建电商销售数据表（复购率分析用） ======================
    print("正在创建 online_retail 表...")
    create_retail_table = """
    CREATE TABLE IF NOT EXISTS online_retail (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        InvoiceNo VARCHAR(20),
        CustomerId INTEGER,
        invoicedate DATETIME
    );
    """
    cursor.execute(create_retail_table)

    # ====================== 3. 插入测试管理员账号 ======================
    print("插入测试账号...")
    # 测试账号：13800138000  密码：123456
    phone = "13800138000"
    raw_pwd = "123456"
    salt = "ai2026"  # 固定盐值
    # 密码加密（和项目登录逻辑一致）
    pwd_encrypted = MD5Util.md5Password(raw_pwd, salt, 10)

    # 插入（不存在则插入）
    cursor.execute("""
        INSERT OR IGNORE INTO user (phone, password, salt, nickname)
        VALUES (?, ?, ?, ?)
    """, (phone, pwd_encrypted, salt, "实训管理员"))

    # ====================== 4. 插入测试数据（用于复购率接口展示） ======================
    print("插入零售测试数据...")
    test_data = [
        (1, "INV001", "2025-01-10"),
        (1, "INV002", "2025-01-15"),
        (2, "INV003", "2025-01-05"),
        (3, "INV004", "2025-02-03"),
        (3, "INV005", "2025-02-10"),
        (4, "INV006", "2025-02-08"),
    ]
    cursor.executemany("""
        INSERT OR IGNORE INTO online_retail (CustomerId, InvoiceNo, invoicedate)
        VALUES (?, ?, ?)
    """, test_data)

    # 提交并关闭
    conn.commit()
    cursor.close()
    conn.close()
    print("✅ 数据库初始化完成！")
    print(f"✅ 测试账号：13800138000 / 123456")
    print(f"✅ 数据库文件：{DB_PATH}")

if __name__ == '__main__':
    init_database()