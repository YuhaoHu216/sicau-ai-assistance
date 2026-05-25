from backend.dao.UserDao import UserDao
from backend.utils.crypto import MD5Util

class UserService:
    # Class-level token cache shared across all instances
    token_cache = {}
    
    def __init__(self):
        self.user_dao = UserDao()
    
    def login(self, phone, password):
        user = self.user_dao.get_by_phone(phone)
        if not user:
            return None
        
        encrypted_pwd = MD5Util.md5Password(password, user['salt'], 10)
        if encrypted_pwd == user['password']:
            token = MD5Util.generateToken()
            UserService.token_cache[token] = {
                'uid': user['uid'],
                'phone': user['phone'],
                'role': user['role'],
                'nickname': user['nickname']
            }
            return token
        return None
    
    def logout(self, token):
        if token in UserService.token_cache:
            del UserService.token_cache[token]
            return True
        return False
    
    def get_user_info(self, token):
        return UserService.token_cache.get(token)
    
    def register(self, phone, password, nickname=None, role='user'):
        existing_user = self.user_dao.get_by_phone(phone)
        if existing_user:
            return None, "手机号已被注册"
        
        salt = MD5Util.generateSalt()
        encrypted_pwd = MD5Util.md5Password(password, salt, 10)
        
        user_data = {
            'phone': phone,
            'password': encrypted_pwd,
            'salt': salt,
            'nickname': nickname or f'用户{phone[-4:]}',
            'role': role
        }
        
        uid = self.user_dao.create(user_data)
        return uid, None
    
    def update_user_info(self, uid, user_data):
        self.user_dao.update(uid, user_data)
    
    def list_users(self, page=1, page_size=10, keyword=None):
        return self.user_dao.list_users(page, page_size, keyword)
    
    def get_user_by_phone(self, phone):
        return self.user_dao.get_by_phone(phone)
    
    def delete_user(self, uid):
        return self.user_dao.delete(uid)