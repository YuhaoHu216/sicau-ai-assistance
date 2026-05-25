from backend.dao.BaseDao import BaseDao

class ChatDao(BaseDao):
    def create_session(self, session_data):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO chat_session (type, name, created_by)
            VALUES (?, ?, ?)
        """, (session_data['type'], session_data.get('name'), session_data['created_by']))
        session_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return session_id
    
    def get_session(self, session_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM chat_session WHERE id = ?", (session_id,))
        row = cursor.fetchone()
        conn.close()
        return self.dict_from_row(row)
    
    def list_sessions(self, user_id, page=1, page_size=20):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT cs.id, cs.type, cs.created_by, cs.created_at, cs.updated_at,
                   CASE 
                       WHEN cs.type = 'single_user' THEN COALESCE(
                           (SELECT u.nickname FROM session_member sm 
                           JOIN user u ON sm.user_id = u.uid 
                           WHERE sm.session_id = cs.id AND sm.user_id != ? LIMIT 1),
                           (SELECT u.nickname FROM session_member sm 
                           JOIN user u ON sm.user_id = u.uid 
                           WHERE sm.session_id = cs.id AND sm.user_id = ? LIMIT 1)
                       )
                       WHEN cs.type = 'single_de' THEN (
                           SELECT de.name FROM session_member sm 
                           JOIN digital_employee de ON sm.de_id = de.id 
                           WHERE sm.session_id = cs.id LIMIT 1
                       )
                       ELSE cs.name
                   END as name,
                   (SELECT content FROM message WHERE session_id = cs.id AND is_deleted = 0 ORDER BY created_at DESC LIMIT 1) as last_message,
                   (SELECT COUNT(*) FROM session_member sm WHERE sm.session_id = cs.id) as member_count
            FROM chat_session cs
            WHERE EXISTS (SELECT 1 FROM session_member sm WHERE sm.session_id = cs.id AND sm.user_id = ?)
            ORDER BY cs.updated_at DESC LIMIT ? OFFSET ?
        """, (user_id, user_id, user_id, page_size, (page - 1) * page_size))
        rows = cursor.fetchall()
        conn.close()
        return self.dict_from_rows(rows)
    
    def add_member(self, session_id, user_id=None, de_id=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO session_member (session_id, user_id, de_id)
            VALUES (?, ?, ?)
        """, (session_id, user_id, de_id))
        conn.commit()
        conn.close()
    
    def create_message(self, message_data):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO message (session_id, sender_id, sender_de_id, content, content_type, reply_to)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (message_data['session_id'], message_data.get('sender_id'), message_data.get('sender_de_id'),
              message_data['content'], message_data.get('content_type', 'text'), message_data.get('reply_to')))
        msg_id = cursor.lastrowid
        
        cursor.execute("UPDATE chat_session SET updated_at = CURRENT_TIMESTAMP WHERE id = ?", (message_data['session_id'],))
        
        conn.commit()
        conn.close()
        return msg_id
    
    def get_messages(self, session_id, page=1, page_size=50):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM message WHERE session_id = ? AND is_deleted = 0", (session_id,))
        total = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT m.*, 
                   CASE 
                       WHEN m.sender_id IS NOT NULL THEN u.nickname
                       WHEN m.sender_de_id IS NOT NULL THEN de.name
                   END as sender_name,
                   CASE 
                       WHEN m.sender_id IS NOT NULL THEN u.avatar
                       WHEN m.sender_de_id IS NOT NULL THEN de.avatar
                   END as avatar
            FROM message m
            LEFT JOIN user u ON m.sender_id = u.uid
            LEFT JOIN digital_employee de ON m.sender_de_id = de.id
            WHERE m.session_id = ? AND m.is_deleted = 0
            ORDER BY m.created_at ASC LIMIT ? OFFSET ?
        """, (session_id, page_size, (page - 1) * page_size))
        rows = cursor.fetchall()
        conn.close()
        
        return self.dict_from_rows(rows), total
    
    def update_message(self, msg_id, content):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE message SET content = ?, is_edited = 1, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (content, msg_id))
        conn.commit()
        conn.close()
    
    def delete_message(self, msg_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE message SET is_deleted = 1 WHERE id = ?", (msg_id,))
        conn.commit()
        conn.close()
    
    def get_session_members(self, session_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM session_member WHERE session_id = ?", (session_id,))
        rows = cursor.fetchall()
        conn.close()
        return self.dict_from_rows(rows)
    
    def get_messages_by_time_range(self, start_time, end_time):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT m.*, 
                   CASE 
                       WHEN m.sender_id IS NOT NULL THEN u.nickname
                       WHEN m.sender_de_id IS NOT NULL THEN de.name
                   END as sender_name,
                   CASE 
                       WHEN m.sender_id IS NOT NULL THEN 'user'
                       WHEN m.sender_de_id IS NOT NULL THEN 'de'
                   END as sender_type,
                   u.phone as sender_phone
            FROM message m
            LEFT JOIN user u ON m.sender_id = u.uid
            LEFT JOIN digital_employee de ON m.sender_de_id = de.id
            WHERE m.is_deleted = 0 
              AND m.created_at >= ? 
              AND m.created_at <= ?
            ORDER BY m.created_at ASC
        """, (start_time, end_time))
        rows = cursor.fetchall()
        conn.close()
        
        return self.dict_from_rows(rows)
    
    def get_all_messages(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT m.*, 
                   CASE 
                       WHEN m.sender_id IS NOT NULL THEN u.nickname
                       WHEN m.sender_de_id IS NOT NULL THEN de.name
                   END as sender_name,
                   CASE 
                       WHEN m.sender_id IS NOT NULL THEN 'user'
                       WHEN m.sender_de_id IS NOT NULL THEN 'de'
                   END as sender_type,
                   u.phone as sender_phone,
                   cs.name as session_name,
                   cs.type as session_type,
                   CASE WHEN cs.type = 'group' THEN 1 ELSE 0 END as is_group
            FROM message m
            LEFT JOIN user u ON m.sender_id = u.uid
            LEFT JOIN digital_employee de ON m.sender_de_id = de.id
            LEFT JOIN chat_session cs ON m.session_id = cs.id
            WHERE m.is_deleted = 0
            ORDER BY m.created_at DESC
            LIMIT 500
        """)
        rows = cursor.fetchall()
        conn.close()
        
        return self.dict_from_rows(rows)