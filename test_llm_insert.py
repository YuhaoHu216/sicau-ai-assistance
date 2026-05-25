import sqlite3
import json
conn = sqlite3.connect("d:/pycharm/pratical training/sicau智能对话系统/backend/ai_chat.db")
cursor = conn.cursor()

cursor.execute("""
    INSERT INTO llm_model (name, api_key, base_url, model_name, status, 
                          quota_total, quota_used, support_function_call, 
                          support_digital_employee, config, description, function_ids)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
""", ("测试模型", "test_api_key", "https://api.openai.com/v1", "gpt-3.5-turbo", 
      "online", 10000, 0, 1, 1, json.dumps({}), "这是一个测试模型", ""))

print(f"插入成功，ID: {cursor.lastrowid}")
conn.commit()

# 验证数据
print("\nllm_model 数据:")
cursor.execute("SELECT * FROM llm_model")
for row in cursor.fetchall():
    print(row)

conn.close()
