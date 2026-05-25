from backend.dao.BaseDao import BaseDao

class UserDao(BaseDao):
    def get_by_phone(self, phone):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM user WHERE phone = ?", (phone,))
        row = cursor.fetchone()
        conn.close()
        return self.dict_from_row(row)
    
    def get_by_id(self, uid):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM user WHERE uid = ?", (uid,))
        row = cursor.fetchone()
        conn.close()
        return self.dict_from_row(row)
    
    def create(self, user_data):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO user (phone, password, salt, nickname, role, avatar)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_data['phone'], user_data['password'], user_data['salt'], 
              user_data.get('nickname'), user_data.get('role', 'user'), user_data.get('avatar')))
        uid = cursor.lastrowid
        conn.commit()
        conn.close()
        return uid
    
    def update(self, uid, user_data):
        conn = self.get_connection()
        cursor = conn.cursor()
        fields = []
        params = []
        
        if 'nickname' in user_data:
            fields.append('nickname = ?')
            params.append(user_data['nickname'])
        if 'avatar' in user_data:
            fields.append('avatar = ?')
            params.append(user_data['avatar'])
        if 'password' in user_data:
            fields.append('password = ?')
            params.append(user_data['password'])
        if 'salt' in user_data:
            fields.append('salt = ?')
            params.append(user_data['salt'])
        if 'role' in user_data:
            fields.append('role = ?')
            params.append(user_data['role'])
        
        if fields:
            params.append(uid)
            cursor.execute(f"UPDATE user SET {', '.join(fields)} WHERE uid = ?", params)
            conn.commit()
        
        conn.close()
    
    def delete(self, uid):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM user WHERE uid = ?", (uid,))
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        return affected > 0
    
    def list_users(self, page=1, page_size=10, keyword=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = "SELECT * FROM user WHERE 1=1"
        params = []
        
        if keyword:
            query += " AND (phone LIKE ? OR nickname LIKE ?)"
            params.extend([f"%{keyword}%", f"%{keyword}%"])
        
        total_query = f"SELECT COUNT(*) FROM ({query}) AS t"
        cursor.execute(total_query, params)
        total = cursor.fetchone()[0]
        
        query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
        params.extend([page_size, (page - 1) * page_size])
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        return self.dict_from_rows(rows), total