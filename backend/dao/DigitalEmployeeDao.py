from backend.dao.BaseDao import BaseDao
import json

class DigitalEmployeeDao(BaseDao):
    def list_de(self, page=1, page_size=10, type_=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = "SELECT * FROM digital_employee WHERE 1=1"
        params = []
        
        if type_:
            query += " AND type = ?"
            params.append(type_)
        
        total_query = f"SELECT COUNT(*) FROM ({query}) AS t"
        cursor.execute(total_query, params)
        total = cursor.fetchone()[0]
        
        query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
        params.extend([page_size, (page - 1) * page_size])
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        return self.dict_from_rows(rows), total
    
    def get_by_id(self, de_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM digital_employee WHERE id = ?", (de_id,))
        row = cursor.fetchone()
        conn.close()
        return self.dict_from_row(row)
    
    def create(self, de_data):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO digital_employee (name, type, description, prompt, llm_model_ids, avatar, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (de_data['name'], de_data['type'], de_data.get('description'), de_data.get('prompt', ''),
              json.dumps(de_data.get('llm_model_ids', [])), de_data.get('avatar'), de_data.get('status', 'active')))
        de_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return de_id
    
    def update(self, de_id, de_data):
        conn = self.get_connection()
        cursor = conn.cursor()
        fields = []
        params = []
        
        if 'name' in de_data:
            fields.append('name = ?')
            params.append(de_data['name'])
        if 'type' in de_data:
            fields.append('type = ?')
            params.append(de_data['type'])
        if 'description' in de_data:
            fields.append('description = ?')
            params.append(de_data['description'])
        if 'prompt' in de_data:
            fields.append('prompt = ?')
            params.append(de_data['prompt'])
        if 'llm_model_ids' in de_data:
            fields.append('llm_model_ids = ?')
            params.append(json.dumps(de_data['llm_model_ids']))
        if 'avatar' in de_data:
            fields.append('avatar = ?')
            params.append(de_data['avatar'])
        if 'status' in de_data:
            fields.append('status = ?')
            params.append(de_data['status'])
        
        if fields:
            params.append(de_id)
            cursor.execute(f"UPDATE digital_employee SET {', '.join(fields)} WHERE id = ?", params)
            conn.commit()
        
        conn.close()
    
    def save_function_relation(self, de_id, function_ids):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM de_function_rel WHERE de_id = ?", (de_id,))
        
        for func_id in function_ids:
            cursor.execute("INSERT INTO de_function_rel (de_id, function_id) VALUES (?, ?)", (de_id, func_id))
        
        conn.commit()
        conn.close()
    
    def delete(self, de_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM digital_employee WHERE id = ?", (de_id,))
        conn.commit()
        conn.close()
    
    def save_prompt_version(self, de_id, version, prompt, is_active=False):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if is_active:
            cursor.execute("UPDATE de_prompt_version SET is_active = 0 WHERE de_id = ?", (de_id,))
        
        cursor.execute("""
            INSERT INTO de_prompt_version (de_id, version, prompt, is_active)
            VALUES (?, ?, ?, ?)
        """, (de_id, version, prompt, 1 if is_active else 0))
        
        conn.commit()
        conn.close()
    
    def get_prompt_versions(self, de_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM de_prompt_version WHERE de_id = ? ORDER BY created_at DESC", (de_id,))
        rows = cursor.fetchall()
        conn.close()
        return self.dict_from_rows(rows)