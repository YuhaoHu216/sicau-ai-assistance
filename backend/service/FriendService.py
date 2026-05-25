from backend.dao.FriendDao import FriendDao
from backend.dao.ChatDao import ChatDao

class FriendService:
    def __init__(self):
        self.friend_dao = FriendDao()
        self.chat_dao = ChatDao()
    
    def add_friend(self, user_id, friend_id):
        if user_id == friend_id:
            return False, "不能添加自己为好友"
        
        if self.friend_dao.is_friend(user_id, friend_id):
            return False, "已经是好友了"
        
        self.friend_dao.add_friend(user_id, friend_id)
        self.friend_dao.add_friend(friend_id, user_id)
        
        return True, "添加好友成功"
    
    def remove_friend(self, user_id, friend_id):
        self.friend_dao.remove_friend(user_id, friend_id)
        self.friend_dao.remove_friend(friend_id, user_id)
        return True, "删除好友成功"
    
    def get_friends(self, user_id, page=1, page_size=50):
        friends = self.friend_dao.get_friends(user_id, page, page_size)
        total = self.friend_dao.get_friend_count(user_id)
        return friends, total
    
    def is_friend(self, user_id, friend_id):
        return self.friend_dao.is_friend(user_id, friend_id)
    
    def get_or_create_single_session(self, user_id, target_user_id):
        if not self.is_friend(user_id, target_user_id):
            return None, "不是好友，无法聊天"
        
        conn = self.chat_dao.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT cs.id FROM chat_session cs
            JOIN session_member sm1 ON cs.id = sm1.session_id AND sm1.user_id = ?
            JOIN session_member sm2 ON cs.id = sm2.session_id AND sm2.user_id = ?
            WHERE cs.type = 'single_user'
            LIMIT 1
        """, (user_id, target_user_id))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return row[0], None
        
        session_data = {
            'type': 'single_user',
            'created_by': user_id
        }
        session_id = self.chat_dao.create_session(session_data)
        self.chat_dao.add_member(session_id, user_id=user_id)
        self.chat_dao.add_member(session_id, user_id=target_user_id)
        
        return session_id, None