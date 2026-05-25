import sqlite3
import os

class BaseDao:
    def __init__(self):
        self.db_path = os.path.join(os.path.dirname(__file__), "../ai_chat.db")
    
    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def dict_from_row(self, row):
        return dict(row) if row else None
    
    def dict_from_rows(self, rows):
        return [dict(row) for row in rows]