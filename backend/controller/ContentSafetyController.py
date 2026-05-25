import json
import sqlite3
import os
from backend.controller.BaseController import BaseController
from backend.service.ContentSafetyService import ContentSafetyService
from backend.dao.ChatDao import ChatDao

class ContentSafetyController(BaseController):
    def initialize(self):
        super().initialize()
        self.safety_service = ContentSafetyService()
        self.chat_dao = ChatDao()
        self.db_path = os.path.join(os.path.dirname(__file__), '..', 'ai_chat.db')
    
    def post(self, action):
        user_info = self.get_current_user()
        if not user_info or user_info['role'] != 'admin':
            self.error(403, "权限不足")
            return
        
        if action == 'detect':
            self.handle_detect()
        elif action == 'get_messages':
            self.handle_get_messages()
        elif action == 'save_violations':
            self.handle_save_violations()
        elif action == 'get_violations':
            self.handle_get_violations()
        else:
            self.error(404, "接口不存在")
    
    def handle_get_messages(self):
        """按时间范围获取消息"""
        try:
            params = json.loads(self.request.body)
            start_time = params.get('start_time')
            end_time = params.get('end_time')
            
            if not start_time or not end_time:
                self.error(400, "缺少时间参数")
                return
            
            messages = self.chat_dao.get_messages_by_time_range(start_time, end_time)
            self.success({
                'messages': messages,
                'count': len(messages)
            })
        except Exception as e:
            self.error(500, str(e))
    
    def handle_detect(self):
        """检测消息内容安全性"""
        try:
            params = json.loads(self.request.body)
            start_time = params.get('start_time')
            end_time = params.get('end_time')
            messages = params.get('messages', [])
            
            # 如果提供了时间范围，先查询消息
            if start_time and end_time:
                messages = self.chat_dao.get_messages_by_time_range(start_time, end_time)
            
            if not messages:
                self.error(400, "没有消息需要检测")
                return
            
            result = self.safety_service.detect_safety(messages)
            self.success(result)
        except Exception as e:
            self.error(500, str(e))

    def handle_save_violations(self):
        """保存违规记录"""
        try:
            params = json.loads(self.request.body)
            violations = params.get('violations', [])
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            for v in violations:
                cursor.execute('''
                    INSERT INTO violation_record (message_id, session_id, sender_name, sender_type, content, violation_type, risk_level)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (v.get('message_id'), v.get('session_id'), v.get('sender_name'), 
                      v.get('sender_type'), v.get('content'), v.get('type'), v.get('risk_level')))
            
            conn.commit()
            conn.close()
            self.success(msg="保存成功")
        except Exception as e:
            self.error(500, str(e))

    def handle_get_violations(self):
        """获取违规记录列表"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT v.id, v.message_id, v.session_id, v.sender_name, v.sender_type, 
                       v.content, v.violation_type, v.risk_level, v.detected_at
                FROM violation_record v
                ORDER BY v.detected_at DESC
                LIMIT 100
            ''')
            rows = cursor.fetchall()
            conn.close()
            
            violations = [{
                'id': r[0],
                'message_id': r[1],
                'session_id': r[2],
                'sender_name': r[3],
                'sender_type': r[4],
                'content': r[5],
                'violation_type': r[6],
                'risk_level': r[7],
                'detected_at': r[8]
            } for r in rows]
            
            self.success({'violations': violations})
        except Exception as e:
            self.error(500, str(e))