import sqlite3
conn = sqlite3.connect("d:/pycharm/pratical training/sicau智能对话系统/backend/ai_chat.db")
cursor = conn.cursor()

try:
    cursor.execute("ALTER TABLE llm_model ADD COLUMN description TEXT DEFAULT ''")
    print("添加 description 字段成功")
except Exception as e:
    print(f"description 字段可能已存在: {e}")

try:
    cursor.execute("ALTER TABLE llm_model ADD COLUMN function_ids TEXT DEFAULT ''")
    print("添加 function_ids 字段成功")
except Exception as e:
    print(f"function_ids 字段可能已存在: {e}")

conn.commit()

# 验证表结构
print("\nllm_model 表结构:")
cursor.execute("PRAGMA table_info(llm_model)")
for row in cursor.fetchall():
    print(row)

conn.close()
