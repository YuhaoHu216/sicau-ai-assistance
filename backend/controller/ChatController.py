import json
from backend.controller.BaseController import BaseController
from backend.service.ChatService import ChatService
from backend.service.FriendService import FriendService

class ChatController(BaseController):
    def initialize(self):
        super().initialize()
        self.chat_service = ChatService()
        self.friend_service = FriendService()
    
    def post(self, action):
        user_info = self.get_current_user()
        if not user_info:
            self.error(401, "未登录")
            return
        
        if action == 'create_session':
            self.handle_create_session(user_info)
        elif action == 'list_sessions':
            self.handle_list_sessions(user_info)
        elif action == 'get_session':
            self.handle_get_session(user_info)
        elif action == 'send_message':
            self.handle_send_message(user_info)
        elif action == 'get_messages':
            self.handle_get_messages(user_info)
        elif action == 'update_message':
            self.handle_update_message(user_info)
        elif action == 'delete_message':
            self.handle_delete_message(user_info)
        elif action == 'add_friend':
            self.handle_add_friend(user_info)
        elif action == 'remove_friend':
            self.handle_remove_friend(user_info)
        elif action == 'get_friends':
            self.handle_get_friends(user_info)
        elif action == 'get_or_create_single_session':
            self.handle_get_or_create_single_session(user_info)
        elif action == 'rename_session':
            self.handle_rename_session(user_info)
        elif action == 'delete_session':
            self.handle_delete_session(user_info)
        elif action == 'all_messages':
            self.handle_get_all_messages(user_info)
        else:
            self.error(404, "接口不存在")
    
    def handle_create_session(self, user_info):
        try:
            params = json.loads(self.request.body)
            session_type = params.get('type', 'single_de')
            de_id = params.get('de_id')
            target_user_id = params.get('target_user_id')
            name = params.get('name')
            
            if session_type == 'group':
                member_ids = params.get('member_ids', [])
                de_ids = params.get('de_ids', [])
                session_id = self.chat_service.create_group_session(user_info['uid'], name, member_ids, de_ids)
            else:
                session_id = self.chat_service.create_single_session(user_info['uid'], de_id, target_user_id)
            
            self.success({'session_id': session_id}, "创建成功")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_list_sessions(self, user_info):
        try:
            page = int(self.get_argument('page', 1))
            page_size = int(self.get_argument('page_size', 20))
            
            sessions = self.chat_service.list_sessions(user_info['uid'], page, page_size)
            self.success(sessions)
        except Exception as e:
            self.error(500, str(e))
    
    def handle_get_session(self, user_info):
        try:
            session_id = int(self.get_argument('id'))
            session = self.chat_service.get_session(session_id)
            
            if session:
                self.success(session)
            else:
                self.error(1, "会话不存在")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_send_message(self, user_info):
        try:
            params = json.loads(self.request.body)
            session_id = params.get('session_id')
            content = params.get('content')
            content_type = params.get('content_type', 'text')
            reply_to = params.get('reply_to')
            
            msg_id, error = self.chat_service.send_message(session_id, user_info['uid'], content, content_type, reply_to)
            
            if error:
                self.error(1, error)
            else:
                self.success({'msg_id': msg_id}, "发送成功")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_get_messages(self, user_info):
        try:
            session_id = int(self.get_argument('session_id'))
            page = int(self.get_argument('page', 1))
            page_size = int(self.get_argument('page_size', 50))
            
            messages, total = self.chat_service.get_messages(session_id, page, page_size)
            self.page_result(messages, total, page, page_size)
        except Exception as e:
            self.error(500, str(e))
    
    def handle_update_message(self, user_info):
        try:
            params = json.loads(self.request.body)
            msg_id = params.get('msg_id')
            content = params.get('content')
            
            self.chat_service.update_message(msg_id, content)
            self.success(msg="更新成功")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_delete_message(self, user_info):
        try:
            msg_id = int(self.get_argument('id'))
            self.chat_service.delete_message(msg_id)
            self.success(msg="删除成功")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_add_friend(self, user_info):
        try:
            params = json.loads(self.request.body)
            friend_phone = params.get('friend_phone')
            
            conn = self.friend_service.friend_dao.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT uid FROM user WHERE phone = ?", (friend_phone,))
            row = cursor.fetchone()
            conn.close()
            
            if not row:
                self.error(1, "用户不存在")
                return
            
            friend_id = row[0]
            success, msg = self.friend_service.add_friend(user_info['uid'], friend_id)
            if success:
                self.success(msg=msg)
            else:
                self.error(1, msg)
        except Exception as e:
            self.error(500, str(e))
    
    def handle_remove_friend(self, user_info):
        try:
            params = json.loads(self.request.body)
            friend_id = params.get('friend_id')
            
            success, msg = self.friend_service.remove_friend(user_info['uid'], friend_id)
            if success:
                self.success(msg=msg)
            else:
                self.error(1, msg)
        except Exception as e:
            self.error(500, str(e))
    
    def handle_get_friends(self, user_info):
        try:
            page = int(self.get_argument('page', 1))
            page_size = int(self.get_argument('page_size', 50))
            
            friends, total = self.friend_service.get_friends(user_info['uid'], page, page_size)
            self.page_result(friends, total, page, page_size)
        except Exception as e:
            self.error(500, str(e))
    
    def handle_get_or_create_single_session(self, user_info):
        try:
            params = json.loads(self.request.body)
            target_user_id = params.get('target_user_id')
            
            session_id, error = self.friend_service.get_or_create_single_session(user_info['uid'], target_user_id)
            
            if error:
                self.error(1, error)
            else:
                self.success({'session_id': session_id})
        except Exception as e:
            self.error(500, str(e))
    
    def handle_rename_session(self, user_info):
        try:
            params = json.loads(self.request.body)
            session_id = params.get('session_id')
            name = params.get('name')
            
            conn = self.chat_service.chat_dao.get_connection()
            cursor = conn.cursor()
            cursor.execute("UPDATE chat_session SET name = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?", (name, session_id))
            conn.commit()
            conn.close()
            self.success(msg="重命名成功")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_delete_session(self, user_info):
        try:
            params = json.loads(self.request.body)
            session_id = params.get('session_id')
            
            conn = self.chat_service.chat_dao.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM session_member WHERE session_id = ? AND user_id = ?", (session_id, user_info['uid']))
            conn.commit()
            conn.close()
            self.success(msg="删除成功")
        except Exception as e:
            self.error(500, str(e))

    def handle_get_all_messages(self, user_info):
        try:
            messages = self.chat_service.get_all_messages()
            self.success({
                'messages': messages,
                'count': len(messages)
            })
        except Exception as e:
            self.error(500, str(e))