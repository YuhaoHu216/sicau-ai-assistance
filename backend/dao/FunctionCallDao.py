from backend.dao.BaseDao import BaseDao
import json

class FunctionCallDao(BaseDao):
    def list_functions(self, page=1, page_size=10, type_=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = """SELECT fc.*, lm.name as llm_model_name 
                   FROM function_call fc 
                   LEFT JOIN llm_model lm ON fc.llm_model_id = lm.id 
                   WHERE 1=1"""
        params = []
        
        if type_:
            query += " AND fc.type = ?"
            params.append(type_)
        
        total_query = f"SELECT COUNT(*) FROM ({query}) AS t"
        cursor.execute(total_query, params)
        total = cursor.fetchone()[0]
        
        query += " ORDER BY fc.created_at DESC LIMIT ? OFFSET ?"
        params.extend([page_size, (page - 1) * page_size])
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        return self.dict_from_rows(rows), total
    
    def get_by_id(self, func_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM function_call WHERE id = ?", (func_id,))
        row = cursor.fetchone()
        conn.close()
        return self.dict_from_row(row)
    
    def create(self, func_data):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO function_call (name, type, description, parameters, config, llm_model_ids, llm_model_id, api_doc_url, enabled)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (func_data['name'], func_data['type'], func_data.get('description'),
              json.dumps(func_data.get('parameters', {})), json.dumps(func_data.get('config', {})),
              json.dumps(func_data.get('llm_model_ids', [])), func_data.get('llm_model_id'),
              func_data.get('api_doc_url', ''), func_data.get('enabled', 1)))
        func_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return func_id
    
    def update(self, func_id, func_data):
        conn = self.get_connection()
        cursor = conn.cursor()
        fields = []
        params = []
        
        if 'name' in func_data:
            fields.append('name = ?')
            params.append(func_data['name'])
        if 'type' in func_data:
            fields.append('type = ?')
            params.append(func_data['type'])
        if 'description' in func_data:
            fields.append('description = ?')
            params.append(func_data['description'])
        if 'parameters' in func_data:
            fields.append('parameters = ?')
            params.append(json.dumps(func_data['parameters']))
        if 'config' in func_data:
            fields.append('config = ?')
            params.append(json.dumps(func_data['config']))
        if 'llm_model_ids' in func_data:
            fields.append('llm_model_ids = ?')
            params.append(json.dumps(func_data['llm_model_ids']))
        if 'llm_model_id' in func_data:
            fields.append('llm_model_id = ?')
            params.append(func_data['llm_model_id'])
        if 'api_doc_url' in func_data:
            fields.append('api_doc_url = ?')
            params.append(func_data['api_doc_url'])
        if 'enabled' in func_data:
            fields.append('enabled = ?')
            params.append(func_data['enabled'])
        
        if fields:
            params.append(func_id)
            cursor.execute(f"UPDATE function_call SET {', '.join(fields)} WHERE id = ?", params)
            conn.commit()
        
        conn.close()
    
    def delete(self, func_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM function_call WHERE id = ?", (func_id,))
        conn.commit()
        conn.close()
    
    def get_functions_by_de_id(self, de_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT fc.* FROM function_call fc
            WHERE fc.id IN (
                SELECT function_id FROM de_function_rel WHERE de_id = ?
            )
        """, (de_id,))
        rows = cursor.fetchall()
        conn.close()
        return self.dict_from_rows(rows)
    
    def log_call(self, log_data):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO function_call_log (function_id, user_id, input_params, output_result, status, error_message, execution_time)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (log_data['function_id'], log_data.get('user_id'), json.dumps(log_data.get('input_params', {})),
              json.dumps(log_data.get('output_result', {})), log_data.get('status', 'success'),
              log_data.get('error_message'), log_data.get('execution_time', 0)))
        conn.commit()
        conn.close()