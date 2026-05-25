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

new_password = "admin123"
new_salt = "admin_salt"
encrypted_pwd = md5Password(new_password, new_salt, 10)

cursor.execute("UPDATE user SET password = ?, salt = ? WHERE phone = '13800138000'", 
              (encrypted_pwd, new_salt))
conn.commit()

print("管理员密码已更新为: admin/admin123")

conn.close()