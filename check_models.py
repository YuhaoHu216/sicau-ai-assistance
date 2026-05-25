import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'backend', 'ai_chat.db')
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print('=== llm_model 表数据 ===')
cursor.execute("SELECT id, name, model_name, base_url, status FROM llm_model")
for row in cursor.fetchall():
    print(row)

conn.close()
