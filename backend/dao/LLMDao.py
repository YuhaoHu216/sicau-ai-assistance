from backend.dao.BaseDao import BaseDao
import json

class LLMDao(BaseDao):
    def list_models(self, page=1, page_size=10):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM llm_model")
        total = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT * FROM llm_model ORDER BY created_at DESC LIMIT ? OFFSET ?
        """, (page_size, (page - 1) * page_size))
        rows = cursor.fetchall()
        conn.close()
        
        return self.dict_from_rows(rows), total
    
    def get_by_id(self, model_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM llm_model WHERE id = ?", (model_id,))
        row = cursor.fetchone()
        conn.close()
        return self.dict_from_row(row)
    
    def create(self, model_data):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO llm_model (name, api_key, base_url, model_name, status, 
                                  quota_total, quota_used, support_function_call, 
                                  support_digital_employee, config, description, function_ids)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (model_data['name'], model_data.get('api_key'), model_data.get('base_url'),
              model_data.get('model_name'), model_data.get('status', 'online'),
              model_data.get('quota_total', 10000), model_data.get('quota_used', 0),
              model_data.get('support_function_call', 0), model_data.get('support_digital_employee', 1),
              json.dumps(model_data.get('config', {})), model_data.get('description', ''),
              model_data.get('function_ids', '')))
        model_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return model_id
    
    def update(self, model_id, model_data):
        conn = self.get_connection()
        cursor = conn.cursor()
        fields = []
        params = []
        
        if 'name' in model_data:
            fields.append('name = ?')
            params.append(model_data['name'])
        if 'api_key' in model_data:
            fields.append('api_key = ?')
            params.append(model_data['api_key'])
        if 'base_url' in model_data:
            fields.append('base_url = ?')
            params.append(model_data['base_url'])
        if 'model_name' in model_data:
            fields.append('model_name = ?')
            params.append(model_data['model_name'])
        if 'status' in model_data:
            fields.append('status = ?')
            params.append(model_data['status'])
        if 'quota_total' in model_data:
            fields.append('quota_total = ?')
            params.append(model_data['quota_total'])
        if 'support_function_call' in model_data:
            fields.append('support_function_call = ?')
            params.append(model_data['support_function_call'])
        if 'support_digital_employee' in model_data:
            fields.append('support_digital_employee = ?')
            params.append(model_data['support_digital_employee'])
        if 'config' in model_data:
            fields.append('config = ?')
            params.append(json.dumps(model_data['config']))
        if 'description' in model_data:
            fields.append('description = ?')
            params.append(model_data['description'])
        if 'function_ids' in model_data:
            fields.append('function_ids = ?')
            params.append(model_data['function_ids'])
        
        if fields:
            params.append(model_id)
            cursor.execute(f"UPDATE llm_model SET {', '.join(fields)} WHERE id = ?", params)
            conn.commit()
        
        conn.close()
    
    def delete(self, model_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM llm_model WHERE id = ?", (model_id,))
        conn.commit()
        conn.close()
    
    def update_quota(self, model_id, used):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE llm_model SET quota_used = quota_used + ? WHERE id = ?", (used, model_id))
        conn.commit()
        conn.close()