from backend.dao.FunctionCallDao import FunctionCallDao
import requests
import json
import random
import sqlite3
import os

class FunctionCallService:
    def __init__(self):
        self.func_dao = FunctionCallDao()
    
    def list_functions(self, page=1, page_size=10, type_=None):
        return self.func_dao.list_functions(page, page_size, type_)
    
    def get_function(self, func_id):
        return self.func_dao.get_by_id(func_id)
    
    def create_function(self, func_data):
        return self.func_dao.create(func_data)
    
    def update_function(self, func_id, func_data):
        self.func_dao.update(func_id, func_data)
    
    def delete_function(self, func_id):
        self.func_dao.delete(func_id)
    
    def execute_function(self, func_id, params, user_id=None):
        func = self.func_dao.get_by_id(func_id)
        if not func:
            return None, "Function不存在"
        
        if not func['enabled']:
            return None, "Function已禁用"
        
        start_time = 0
        result = None
        error = None
        
        try:
            func_type = func['type']
            
            if func_type == 'weather':
                result = self._execute_weather(params)
            elif func_type == 'dujitang':
                result = self._execute_dujitang(params)
            elif func_type == 'hotsearch':
                result = self._execute_hotsearch(params)
            elif func_type == 'random':
                result = self._execute_random(params)
            elif func_type == 'sql':
                result = self._execute_sql(params)
            elif func_type == 'api':
                result = self._execute_api(func, params)
            else:
                error = f"未知的Function类型: {func_type}"
                
        except Exception as e:
            error = str(e)
        
        self.func_dao.log_call({
            'function_id': func_id,
            'user_id': user_id,
            'input_params': params,
            'output_result': result,
            'status': 'success' if not error else 'failed',
            'error_message': error,
            'execution_time': 0
        })
        
        return result, error
    
    def _execute_weather(self, params):
        city = params.get('city', '北京')
        return {
            'city': city,
            'temperature': random.randint(15, 35),
            'weather': random.choice(['晴天', '多云', '阴天', '小雨']),
            'wind': random.choice(['微风', '东风', '西风']),
            'humidity': random.randint(30, 80)
        }
    
    def _execute_dujitang(self, params):
        dujitang_list = [
            "你努力了这么久，上帝都看不下去了，于是把你的努力清零了。",
            "比你优秀的人还比你努力，那你努力还有什么用呢？",
            "人生就像打电话，不是你先挂，就是我先挂。",
            "你以为你累得像条狗，其实狗都没你这么累。",
            "条条大路通罗马，而有些人就生在罗马。",
            "不要抱怨生活，因为生活根本不知道你是谁。"
        ]
        return {'content': random.choice(dujitang_list)}
    
    def _execute_hotsearch(self, params):
        hot_list = [
            {'rank': 1, 'title': '某某明星宣布结婚', 'hot': 9999999},
            {'rank': 2, 'title': '新政策发布', 'hot': 8888888},
            {'rank': 3, 'title': '科技新品发布会', 'hot': 7777777},
            {'rank': 4, 'title': '体育赛事精彩回顾', 'hot': 6666666},
            {'rank': 5, 'title': '美食探店推荐', 'hot': 5555555}
        ]
        return {'list': hot_list}
    
    def _execute_random(self, params):
        min_val = params.get('min', 0)
        max_val = params.get('max', 100)
        return {'result': random.randint(min_val, max_val)}
    
    def _execute_sql(self, params):
        sql = params.get('sql')
        if not sql:
            return None
        
        db_path = os.path.join(os.path.dirname(__file__), "../ai_chat.db")
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        try:
            cursor.execute(sql)
            if sql.strip().upper().startswith('SELECT'):
                rows = cursor.fetchall()
                result = [dict(row) for row in rows]
            else:
                conn.commit()
                result = {'affected_rows': cursor.rowcount}
        except Exception as e:
            conn.close()
            raise e
        
        conn.close()
        return result
    
    def _execute_api(self, func, params):
        config = json.loads(func.get('config', '{}'))
        url = config.get('url', '')
        method = config.get('method', 'GET')
        
        headers = config.get('headers', {})
        data = params
        
        response = requests.request(method, url, headers=headers, json=data, timeout=30)
        return response.json()