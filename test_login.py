import sqlite3
import hashlib

DB_PATH = 'backend/ai_chat.db'

def md5Password(password, salt, times):
    result = password + salt
    for _ in range(times):
        result = hashlib.md5(result.encode('utf-8')).hexdigest()
    return result

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("SELECT uid, phone, password, salt, nickname, role FROM user")
users = cursor.fetchall()

print("数据库中的用户:")
for user in users:
    uid, phone, password, salt, nickname, role = user
    print(f"  UID: {uid}, Phone: {phone}, Role: {role}")

test_password = "123456"
expected_hash = md5Password(test_password, "ai2026", 10)
print(f"\n测试密码 '{test_password}' 的加密结果:")
print(f"  预期 (使用salt='ai2026'): {expected_hash}")

cursor.execute("SELECT password, salt FROM user WHERE phone = '13800138001'")
result = cursor.fetchone()
if result:
    stored_password, stored_salt = result
    print(f"  数据库存储: {stored_password}")
    print(f"  数据库salt: {stored_salt}")

    test_hash = md5Password(test_password, stored_salt, 10)
    print(f"  使用数据库salt测试: {test_hash}")
    print(f"  密码匹配: {test_hash == stored_password}")

conn.close()