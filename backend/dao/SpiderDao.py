from backend.dao.BaseDao import BaseDao
import json

class SpiderDao(BaseDao):
    def list_sources(self, page=1, page_size=10, keyword=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = "SELECT * FROM spider_source WHERE 1=1"
        params = []
        
        if keyword:
            query += " AND (name LIKE ? OR target_url LIKE ?)"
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
    
    def get_source_by_id(self, source_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM spider_source WHERE id = ?", (source_id,))
        row = cursor.fetchone()
        conn.close()
        return self.dict_from_row(row)
    
    def create_source(self, source_data):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO spider_source (name, target_url, headers, parse_rules, enabled, version, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (source_data['name'], source_data['target_url'], 
              json.dumps(source_data.get('headers', {})), 
              json.dumps(source_data.get('parse_rules', {})),
              source_data.get('enabled', 1), source_data.get('version', '1.0'), source_data['created_by']))
        source_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return source_id
    
    def update_source(self, source_id, source_data):
        conn = self.get_connection()
        cursor = conn.cursor()
        fields = []
        params = []
        
        if 'name' in source_data:
            fields.append('name = ?')
            params.append(source_data['name'])
        if 'target_url' in source_data:
            fields.append('target_url = ?')
            params.append(source_data['target_url'])
        if 'headers' in source_data:
            fields.append('headers = ?')
            params.append(json.dumps(source_data['headers']))
        if 'parse_rules' in source_data:
            fields.append('parse_rules = ?')
            params.append(json.dumps(source_data['parse_rules']))
        if 'enabled' in source_data:
            fields.append('enabled = ?')
            params.append(source_data['enabled'])
        if 'version' in source_data:
            fields.append('version = ?')
            params.append(source_data['version'])
        
        if fields:
            params.append(source_id)
            cursor.execute(f"UPDATE spider_source SET {', '.join(fields)} WHERE id = ?", params)
            conn.commit()
        
        conn.close()
    
    def delete_source(self, source_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM spider_source WHERE id = ?", (source_id,))
        conn.commit()
        conn.close()
    
    def create_task(self, task_data):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO crawl_task (keyword, spider_source_id, depth, max_count, timeout, status, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (task_data.get('keyword'), task_data['spider_source_id'], task_data.get('depth', 1),
              task_data.get('max_count', 10), task_data.get('timeout', 300), 'queued', task_data['created_by']))
        task_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return task_id
    
    def get_task(self, task_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM crawl_task WHERE id = ?", (task_id,))
        row = cursor.fetchone()
        conn.close()
        return self.dict_from_row(row)
    
    def list_tasks(self, page=1, page_size=10, status=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = "SELECT * FROM crawl_task WHERE 1=1"
        params = []
        
        if status:
            query += " AND status = ?"
            params.append(status)
        
        total_query = f"SELECT COUNT(*) FROM ({query}) AS t"
        cursor.execute(total_query, params)
        total = cursor.fetchone()[0]
        
        query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
        params.extend([page_size, (page - 1) * page_size])
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        return self.dict_from_rows(rows), total
    
    def update_task(self, task_id, task_data):
        conn = self.get_connection()
        cursor = conn.cursor()
        fields = []
        params = []
        
        if 'status' in task_data:
            fields.append('status = ?')
            params.append(task_data['status'])
        if 'progress' in task_data:
            fields.append('progress = ?')
            params.append(task_data['progress'])
        if 'result_count' in task_data:
            fields.append('result_count = ?')
            params.append(task_data['result_count'])
        if 'error_message' in task_data:
            fields.append('error_message = ?')
            params.append(task_data['error_message'])
        if 'completed_at' in task_data:
            fields.append('completed_at = ?')
            params.append(task_data['completed_at'])
        
        if fields:
            params.append(task_id)
            cursor.execute(f"UPDATE crawl_task SET {', '.join(fields)} WHERE id = ?", params)
            conn.commit()
        
        conn.close()
    
    def create_news(self, news_data):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO news_info (title, content, raw_content, source_url, crawl_task_id, spider_source_id)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (news_data['title'], news_data.get('content'), news_data.get('raw_content'),
              news_data.get('source_url'), news_data.get('crawl_task_id'), news_data.get('spider_source_id')))
        news_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return news_id
    
    def list_news(self, page=1, page_size=20, keyword=None, source_id=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = "SELECT * FROM news_info WHERE 1=1"
        params = []
        
        if keyword:
            query += " AND (title LIKE ? OR content LIKE ?)"
            params.extend([f"%{keyword}%", f"%{keyword}%"])
        if source_id:
            query += " AND spider_source_id = ?"
            params.append(source_id)
        
        total_query = f"SELECT COUNT(*) FROM ({query}) AS t"
        cursor.execute(total_query, params)
        total = cursor.fetchone()[0]
        
        query += " ORDER BY crawl_time DESC LIMIT ? OFFSET ?"
        params.extend([page_size, (page - 1) * page_size])
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        return self.dict_from_rows(rows), total
    
    def get_news(self, news_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM news_info WHERE id = ?", (news_id,))
        row = cursor.fetchone()
        conn.close()
        return self.dict_from_row(row)