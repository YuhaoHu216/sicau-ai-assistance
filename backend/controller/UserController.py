import json
from backend.controller.BaseController import BaseController

class UserController(BaseController):
    def post(self, action):
        if action == 'login':
            self.handle_login()
        elif action == 'register':
            self.handle_register()
        elif action == 'logout':
            self.handle_logout()
        elif action == 'info':
            self.handle_info()
        elif action == 'update':
            self.handle_update()
        elif action == 'list':
            self.handle_list()
        elif action == 'get_by_phone':
            self.handle_get_by_phone()
        elif action == 'delete':
            self.handle_delete()
        elif action == 'create':
            self.handle_create()
        else:
            self.error(404, "接口不存在")
    
    def handle_login(self):
        try:
            params = json.loads(self.request.body)
            phone = params.get('phone')
            password = params.get('password')
            
            token = self.user_service.login(phone, password)
            
            if token:
                self.set_header('token', token)
                user_info = self.user_service.get_user_info(token)
                self.success({
                    'token': token,
                    'user': user_info
                }, "登录成功")
            else:
                self.error(1, "手机号或密码错误")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_register(self):
        try:
            params = json.loads(self.request.body)
            phone = params.get('phone')
            password = params.get('password')
            nickname = params.get('nickname')
            
            uid, error = self.user_service.register(phone, password, nickname)
            
            if error:
                self.error(1, error)
            else:
                self.success({'uid': uid}, "注册成功")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_create(self):
        try:
            user_info = self.get_current_user()
            if not user_info or user_info['role'] != 'admin':
                self.error(403, "权限不足")
                return
            
            params = json.loads(self.request.body)
            phone = params.get('phone')
            password = params.get('password')
            nickname = params.get('nickname')
            role = params.get('role', 'user')
            
            uid, error = self.user_service.register(phone, password, nickname, role)
            
            if error:
                self.error(1, error)
            else:
                self.success({'uid': uid}, "创建成功")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_logout(self):
        try:
            token = self.request.headers.get('token')
            success = self.user_service.logout(token)
            
            if success:
                self.success(msg="退出成功")
            else:
                self.error(1, "退出失败")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_info(self):
        try:
            user_info = self.get_current_user()
            
            if user_info:
                self.success(user_info)
            else:
                self.error(401, "未登录")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_update(self):
        try:
            user_info = self.get_current_user()
            if not user_info:
                self.error(401, "未登录")
                return
            
            params = json.loads(self.request.body)
            
            # 管理员可以更新任何用户，普通用户只能更新自己
            target_uid = params.get('uid', user_info['uid'])
            if user_info['role'] != 'admin' and target_uid != user_info['uid']:
                self.error(403, "权限不足")
                return
            
            update_data = {}
            
            if 'nickname' in params:
                update_data['nickname'] = params['nickname']
            if 'avatar' in params:
                update_data['avatar'] = params['avatar']
            if 'role' in params and user_info['role'] == 'admin':
                update_data['role'] = params['role']
            
            self.user_service.update_user_info(target_uid, update_data)
            self.success(msg="更新成功")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_list(self):
        try:
            user_info = self.get_current_user()
            if not user_info or user_info['role'] != 'admin':
                self.error(403, "权限不足")
                return
            
            page = int(self.get_argument('page', 1))
            page_size = int(self.get_argument('page_size', 10))
            keyword = self.get_argument('keyword', None)
            
            users, total = self.user_service.list_users(page, page_size, keyword)
            self.page_result(users, total, page, page_size)
        except Exception as e:
            self.error(500, str(e))
    
    def handle_delete(self):
        try:
            user_info = self.get_current_user()
            if not user_info or user_info['role'] != 'admin':
                self.error(403, "权限不足")
                return
            
            uid = int(self.get_argument('uid'))
            
            success = self.user_service.delete_user(uid)
            if success:
                self.success(msg="删除成功")
            else:
                self.error(1, "删除失败")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_get_by_phone(self):
        try:
            phone = self.get_argument('phone')
            
            user = self.user_service.get_user_by_phone(phone)
            if user:
                self.success(user)
            else:
                self.error(1, "用户不存在")
        except Exception as e:
            self.error(500, str(e))