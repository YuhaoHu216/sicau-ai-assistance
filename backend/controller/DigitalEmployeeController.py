import json
from backend.controller.BaseController import BaseController
from backend.service.DigitalEmployeeService import DigitalEmployeeService

class DigitalEmployeeController(BaseController):
    def initialize(self):
        super().initialize()
        self.de_service = DigitalEmployeeService()
    
    def post(self, action):
        if action == 'list':
            self.handle_list()
        elif action == 'get':
            self.handle_get()
        elif action == 'create':
            self.handle_create()
        elif action == 'update':
            self.handle_update()
        elif action == 'delete':
            self.handle_delete()
        elif action == 'chat':
            self.handle_chat()
        elif action == 'versions':
            self.handle_versions()
        elif action == 'save_version':
            self.handle_save_version()
        else:
            self.error(404, "接口不存在")
    
    def handle_list(self):
        try:
            page = int(self.get_argument('page', 1))
            page_size = int(self.get_argument('page_size', 10))
            type_ = self.get_argument('type', None)
            
            des, total = self.de_service.list_de(page, page_size, type_)
            self.page_result(des, total, page, page_size)
        except Exception as e:
            self.error(500, str(e))
    
    def handle_get(self):
        try:
            de_id = int(self.get_argument('id'))
            de = self.de_service.get_de(de_id)
            
            if de:
                self.success(de)
            else:
                self.error(1, "数字员工不存在")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_create(self):
        user_info = self.get_current_user()
        if not user_info or user_info['role'] != 'admin':
            self.error(403, "权限不足")
            return
        
        try:
            params = json.loads(self.request.body)
            de_id = self.de_service.create_de(params)
            
            if de_id:
                self.success({'id': de_id}, "创建成功")
            else:
                self.error(1, "创建失败")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_update(self):
        user_info = self.get_current_user()
        if not user_info or user_info['role'] != 'admin':
            self.error(403, "权限不足")
            return
        
        try:
            params = json.loads(self.request.body)
            de_id = params.get('id')
            
            if not de_id:
                self.error(1, "缺少ID")
                return
            
            del params['id']
            self.de_service.update_de(de_id, params)
            self.success(msg="更新成功")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_delete(self):
        user_info = self.get_current_user()
        if not user_info or user_info['role'] != 'admin':
            self.error(403, "权限不足")
            return
        
        try:
            de_id = int(self.get_argument('id'))
            self.de_service.delete_de(de_id)
            self.success(msg="删除成功")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_chat(self):
        user_info = self.get_current_user()
        if not user_info:
            self.error(401, "未登录")
            return
        
        try:
            params = json.loads(self.request.body)
            de_id = params.get('de_id')
            message = params.get('message')
            
            response, error = self.de_service.chat_with_de(de_id, message)
            
            if error:
                self.error(1, error)
            else:
                self.success({'response': response})
        except Exception as e:
            self.error(500, str(e))
    
    def handle_versions(self):
        try:
            de_id = int(self.get_argument('id'))
            versions = self.de_service.get_prompt_versions(de_id)
            self.success(versions)
        except Exception as e:
            self.error(500, str(e))
    
    def handle_save_version(self):
        user_info = self.get_current_user()
        if not user_info or user_info['role'] != 'admin':
            self.error(403, "权限不足")
            return
        
        try:
            params = json.loads(self.request.body)
            de_id = params.get('de_id')
            version = params.get('version')
            prompt = params.get('prompt')
            is_active = params.get('is_active', False)
            
            self.de_service.save_prompt_version(de_id, version, prompt, is_active)
            self.success(msg="保存成功")
        except Exception as e:
            self.error(500, str(e))