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

    def update_news(self, news_id, news_data):
        conn = self.get_connection()
        cursor = conn.cursor()
        fields = []
        params = []

        if 'title' in news_data:
            fields.append('title = ?')
            params.append(news_data['title'])
        if 'content' in news_data:
            fields.append('content = ?')
            params.append(news_data['content'])
        if 'raw_content' in news_data:
            fields.append('raw_content = ?')
            params.append(news_data['raw_content'])
        if 'source_url' in news_data:
            fields.append('source_url = ?')
            params.append(news_data['source_url'])
        if 'retention_days' in news_data:
            fields.append('retention_days = ?')
            params.append(news_data['retention_days'])

        if fields:
            params.append(news_id)
            cursor.execute(f"UPDATE news_info SET {', '.join(fields)} WHERE id = ?", params)
            conn.commit()

        conn.close()

    def delete_news(self, news_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM news_info WHERE id = ?", (news_id,))
        conn.commit()
        conn.close()

    def delete_news_batch(self, news_ids):
        if not news_ids:
            return 0
        conn = self.get_connection()
        cursor = conn.cursor()
        placeholders = ','.join(['?' for _ in news_ids])
        cursor.execute(f"DELETE FROM news_info WHERE id IN ({placeholders})", news_ids)
        deleted = cursor.rowcount
        conn.commit()
        conn.close()
        return deleted

    def cleanup_news_by_retention(self, retention_days):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM news_info WHERE retention_days > 0 AND crawl_time < datetime('now', '-' || ? || ' days')",
            (str(retention_days),)
        )
        deleted = cursor.rowcount
        conn.commit()
        conn.close()
        return deleted

    def save_source_version(self, source_id, version, headers, parse_rules, is_active=True):
        conn = self.get_connection()
        cursor = conn.cursor()

        if is_active:
            cursor.execute("UPDATE spider_source_version SET is_active = 0 WHERE source_id = ?", (source_id,))

        cursor.execute("""
            INSERT INTO spider_source_version (source_id, version, headers, parse_rules, is_active)
            VALUES (?, ?, ?, ?, ?)
        """, (source_id, version, json.dumps(headers), json.dumps(parse_rules), 1 if is_active else 0))

        conn.commit()
        conn.close()

    def get_source_versions(self, source_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM spider_source_version WHERE source_id = ? ORDER BY created_at DESC",
            (source_id,)
        )
        rows = cursor.fetchall()
        conn.close()
        return self.dict_from_rows(rows)

    def get_source_version_by_id(self, version_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM spider_source_version WHERE id = ?", (version_id,))
        row = cursor.fetchone()
        conn.close()
        return self.dict_from_row(row)

    def set_active_version(self, source_id, version_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE spider_source_version SET is_active = 0 WHERE source_id = ?", (source_id,))
        cursor.execute("UPDATE spider_source_version SET is_active = 1 WHERE id = ?", (version_id,))
        conn.commit()
        conn.close()

    def pause_task(self, task_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE crawl_task SET status = 'paused', is_paused = 1 WHERE id = ? AND status = 'running'",
            (task_id,)
        )
        conn.commit()
        conn.close()

    def resume_task(self, task_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE crawl_task SET status = 'running', is_paused = 0 WHERE id = ? AND status = 'paused'",
            (task_id,)
        )
        conn.commit()
        conn.close()

    def stop_task(self, task_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE crawl_task SET status = 'failed', error_message = '用户手动终止' WHERE id = ? AND status IN ('running', 'paused')",
            (task_id,)
        )
        conn.commit()
        conn.close()

    def retry_task(self, task_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE crawl_task SET status = 'queued', progress = 0, error_message = NULL, is_paused = 0 WHERE id = ? AND status IN ('failed', 'paused')",
            (task_id,)
        )
        conn.commit()
        conn.close()

    def delete_task(self, task_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM crawl_task WHERE id = ?", (task_id,))
        conn.commit()
        conn.close()

    def list_news_enhanced(self, page=1, page_size=20, keyword=None, source_id=None,
                           date_from=None, date_to=None, title_keyword=None):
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
        if date_from:
            query += " AND crawl_time >= ?"
            params.append(date_from)
        if date_to:
            query += " AND crawl_time <= ?"
            params.append(date_to)
        if title_keyword:
            query += " AND title LIKE ?"
            params.append(f"%{title_keyword}%")

        total_query = f"SELECT COUNT(*) FROM ({query}) AS t"
        cursor.execute(total_query, params)
        total = cursor.fetchone()[0]

        query += " ORDER BY crawl_time DESC LIMIT ? OFFSET ?"
        params.extend([page_size, (page - 1) * page_size])

        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()

        return self.dict_from_rows(rows), total

    def list_sources_simple(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM spider_source WHERE enabled = 1 ORDER BY name")
        rows = cursor.fetchall()
        conn.close()
        return self.dict_from_rows(rows)

    def get_next_queued_task(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM crawl_task WHERE status = 'queued' ORDER BY created_at ASC LIMIT 1"
        )
        row = cursor.fetchone()
        conn.close()
        return self.dict_from_row(row)

    def count_running_tasks(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM crawl_task WHERE status = 'running'")
        count = cursor.fetchone()[0]
        conn.close()
        return count