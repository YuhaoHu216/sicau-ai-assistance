from backend.dao.ChatDao import ChatDao
from backend.service.DigitalEmployeeService import DigitalEmployeeService
import json

class ChatService:
    def __init__(self):
        self.chat_dao = ChatDao()
        self.de_service = DigitalEmployeeService()
    
    def create_single_session(self, user_id, de_id=None, target_user_id=None):
        session_type = 'single_de' if de_id else 'single_user'
        
        session_data = {
            'type': session_type,
            'created_by': user_id
        }
        
        session_id = self.chat_dao.create_session(session_data)
        
        self.chat_dao.add_member(session_id, user_id=user_id)
        
        if de_id:
            self.chat_dao.add_member(session_id, de_id=de_id)
        elif target_user_id:
            self.chat_dao.add_member(session_id, user_id=target_user_id)
        
        return session_id
    
    def create_group_session(self, user_id, name, member_ids=None, de_ids=None):
        session_data = {
            'type': 'group',
            'name': name,
            'created_by': user_id
        }
        
        session_id = self.chat_dao.create_session(session_data)
        
        self.chat_dao.add_member(session_id, user_id=user_id)
        
        if member_ids:
            for mid in member_ids:
                self.chat_dao.add_member(session_id, user_id=mid)
        
        if de_ids:
            for did in de_ids:
                self.chat_dao.add_member(session_id, de_id=did)
        
        return session_id
    
    def get_session(self, session_id):
        return self.chat_dao.get_session(session_id)
    
    def list_sessions(self, user_id, page=1, page_size=20):
        return self.chat_dao.list_sessions(user_id, page, page_size)
    
    def send_message(self, session_id, sender_id, content, content_type='text', reply_to=None):
        session = self.chat_dao.get_session(session_id)
        if not session:
            return None, "会话不存在"
        
        print(f"[DEBUG] 会话类型: {session.get('type')}")
        
        message_data = {
            'session_id': session_id,
            'sender_id': sender_id,
            'content': content,
            'content_type': content_type,
            'reply_to': reply_to
        }
        
        msg_id = self.chat_dao.create_message(message_data)
        
        if session['type'] == 'single_de':
            print("[DEBUG] 检测到数字员工会话，尝试获取数字员工ID")
            members = self.chat_dao.get_session_members(session_id)
            de_id = None
            for member in members:
                if member['de_id']:
                    de_id = member['de_id']
                    break
            
            if de_id:
                print(f"[DEBUG] 找到数字员工ID: {de_id}")
                response, error = self.de_service.chat_with_de(de_id, content)
                if response:
                    print(f"[DEBUG] 数字员工回复: {response[:50]}...")
                    self.chat_dao.create_message({
                        'session_id': session_id,
                        'sender_de_id': de_id,
                        'content': response,
                        'content_type': 'text'
                    })
                else:
                    print(f"[DEBUG] 数字员工未回复，错误: {error}")
            else:
                print("[DEBUG] 未找到数字员工ID")
        
        elif session['type'] == 'group':
            print("[DEBUG] 检测到群聊会话")
            print(f"[DEBUG] 消息内容: {content}")
            at_de_info = self._parse_at_de_message(content)
            print(f"[DEBUG] @解析结果: {at_de_info}")
            if at_de_info:
                de_id, message_text = at_de_info
                members = self.chat_dao.get_session_members(session_id)
                de_ids_in_group = [m['de_id'] for m in members if m['de_id']]
                print(f"[DEBUG] 群内数字员工ID列表: {de_ids_in_group}")
                print(f"[DEBUG] 目标数字员工ID: {de_id}")
                
                if de_id in de_ids_in_group:
                    print(f"[DEBUG] 数字员工在群内，开始回复")
                    response, error = self.de_service.chat_with_de(de_id, message_text)
                    if response:
                        print(f"[DEBUG] 数字员工回复成功: {response[:50]}...")
                        self.chat_dao.create_message({
                            'session_id': session_id,
                            'sender_de_id': de_id,
                            'content': response,
                            'content_type': 'text'
                        })
                    else:
                        print(f"[DEBUG] 数字员工回复失败: {error}")
                else:
                    print(f"[DEBUG] 数字员工不在群内")
            else:
                print("[DEBUG] 未检测到@数字员工")
        
        return msg_id, None
    
    def _parse_at_de_message(self, content):
        try:
            import re
            from backend.dao.DigitalEmployeeDao import DigitalEmployeeDao
            
            print(f"[DEBUG] 开始解析@消息: {repr(content)}")
            content_str = str(content).strip()
            print(f"[DEBUG] 处理后内容: {repr(content_str)}")
            
            match = re.match(r'^@(.+?)\s+(.+)$', content_str)
            print(f"[DEBUG] 正则匹配结果: {match}")
            
            if match:
                at_target = match.group(1).strip()
                message_text = match.group(2).strip()
                print(f"[DEBUG] @目标: {repr(at_target)}, 消息文本: {repr(message_text)}")
                
                try:
                    de_id = int(at_target)
                    print(f"[DEBUG] 解析为ID: {de_id}")
                    return de_id, message_text
                except ValueError:
                    print(f"[DEBUG] 不是数字ID，尝试按名字查找")
                    de_dao = DigitalEmployeeDao()
                    de_result = de_dao.list_de()
                    print(f"[DEBUG] 数字员工查询结果: {de_result}")
                    de_list = de_result[0] if isinstance(de_result, tuple) else de_result
                    print(f"[DEBUG] 数字员工列表: {de_list}")
                    for de in de_list:
                        de_name = de.get('name', '')
                        print(f"[DEBUG] 比较: {repr(de_name)} == {repr(at_target)}")
                        if de_name == at_target:
                            de_id = de.get('id')
                            print(f"[DEBUG] 找到匹配的数字员工ID: {de_id}")
                            return de_id, message_text
                    print("[DEBUG] 未找到匹配的数字员工")
                    return None
            print("[DEBUG] 未匹配到@格式")
            return None
        except Exception as e:
            print(f"[DEBUG] _parse_at_de_message 异常: {e}")
            import traceback
            print(f"[DEBUG] 异常堆栈: {traceback.format_exc()}")
            return None
    
    def get_messages(self, session_id, page=1, page_size=50):
        return self.chat_dao.get_messages(session_id, page, page_size)
    
    def update_message(self, msg_id, content):
        self.chat_dao.update_message(msg_id, content)
    
    def delete_message(self, msg_id):
        self.chat_dao.delete_message(msg_id)

    def get_all_messages(self):
        return self.chat_dao.get_all_messages()