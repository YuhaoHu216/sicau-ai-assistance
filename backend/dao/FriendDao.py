from backend.dao.BaseDao import BaseDao

class FriendDao(BaseDao):
    def add_friend(self, user_id, friend_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO friend_relation (user_id, friend_id, status)
                VALUES (?, ?, 'accepted')
            """, (user_id, friend_id))
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            return False
        finally:
            conn.close()
    
    def remove_friend(self, user_id, friend_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM friend_relation WHERE user_id = ? AND friend_id = ?", (user_id, friend_id))
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            return False
        finally:
            conn.close()
    
    def get_friends(self, user_id, page=1, page_size=50):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT u.uid, u.phone, u.nickname, u.avatar, u.role, fr.created_at
            FROM friend_relation fr
            JOIN user u ON fr.friend_id = u.uid
            WHERE fr.user_id = ?
            ORDER BY fr.created_at DESC LIMIT ? OFFSET ?
        """, (user_id, page_size, (page - 1) * page_size))
        rows = cursor.fetchall()
        conn.close()
        return self.dict_from_rows(rows)
    
    def is_friend(self, user_id, friend_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT COUNT(*) FROM friend_relation 
            WHERE user_id = ? AND friend_id = ?
        """, (user_id, friend_id))
        count = cursor.fetchone()[0]
        conn.close()
        return count > 0
    
    def get_friend_count(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM friend_relation WHERE user_id = ?", (user_id,))
        count = cursor.fetchone()[0]
        conn.close()
        return count