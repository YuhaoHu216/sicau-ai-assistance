import sqlite3
conn = sqlite3.connect("d:/pycharm/pratical training/sicau智能对话系统/backend/ai_chat.db")
cursor = conn.cursor()
cursor.execute("SELECT * FROM llm_model")
rows = cursor.fetchall()
print(f"llm_model 有 {len(rows)} 条记录:")
for row in rows:
    print(row)
conn.close()
