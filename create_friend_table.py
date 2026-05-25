import sqlite3

conn = sqlite3.connect('backend/ai_chat.db')
cursor = conn.cursor()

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

conn.commit()
print("friend_relation table created successfully")

cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [row[0] for row in cursor.fetchall()]
print("Tables:", tables)

conn.close()