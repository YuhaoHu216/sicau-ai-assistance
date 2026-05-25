from backend.dao.BaseDao import BaseDao
import json

class AIAnalysisDao(BaseDao):
    def create_session(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO ai_analysis_session (user_id, context)
            VALUES (?, ?)
        """, (user_id, json.dumps([])))
        session_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return session_id
    
    def get_session(self, session_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM ai_analysis_session WHERE id = ?", (session_id,))
        row = cursor.fetchone()
        conn.close()
        return self.dict_from_row(row)
    
    def update_session(self, session_id, context, title=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        fields = ['context = ?']
        params = [json.dumps(context)]
        
        if title:
            fields.append('title = ?')
            params.append(title)
        
        params.append(session_id)
        cursor.execute(f"UPDATE ai_analysis_session SET {', '.join(fields)}, updated_at = CURRENT_TIMESTAMP WHERE id = ?", params)
        conn.commit()
        conn.close()
    
    def list_sessions(self, user_id, page=1, page_size=10):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM ai_analysis_session WHERE user_id = ?", (user_id,))
        total = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT * FROM ai_analysis_session WHERE user_id = ?
            ORDER BY updated_at DESC LIMIT ? OFFSET ?
        """, (user_id, page_size, (page - 1) * page_size))
        rows = cursor.fetchall()
        conn.close()
        
        return self.dict_from_rows(rows), total
    
    def delete_session(self, session_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM ai_analysis_session WHERE id = ?", (session_id,))
        conn.commit()
        conn.close()