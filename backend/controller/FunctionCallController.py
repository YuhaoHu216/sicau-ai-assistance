import json
from backend.controller.BaseController import BaseController
from backend.service.FunctionCallService import FunctionCallService

class FunctionCallController(BaseController):
    def initialize(self):
        super().initialize()
        self.func_service = FunctionCallService()
    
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
        elif action == 'execute':
            self.handle_execute()
        else:
            self.error(404, "接口不存在")
    
    def handle_list(self):
        try:
            page = int(self.get_argument('page', 1))
            page_size = int(self.get_argument('page_size', 10))
            type_ = self.get_argument('type', None)
            
            funcs, total = self.func_service.list_functions(page, page_size, type_)
            self.page_result(funcs, total, page, page_size)
        except Exception as e:
            self.error(500, str(e))
    
    def handle_get(self):
        try:
            func_id = int(self.get_argument('id'))
            func = self.func_service.get_function(func_id)
            
            if func:
                self.success(func)
            else:
                self.error(1, "Function不存在")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_create(self):
        user_info = self.get_current_user()
        if not user_info or user_info['role'] != 'admin':
            self.error(403, "权限不足")
            return
        
        try:
            params = json.loads(self.request.body)
            func_id = self.func_service.create_function(params)
            
            if func_id:
                self.success({'id': func_id}, "创建成功")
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
            func_id = params.get('id')
            
            if not func_id:
                self.error(1, "缺少ID")
                return
            
            del params['id']
            self.func_service.update_function(func_id, params)
            self.success(msg="更新成功")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_delete(self):
        user_info = self.get_current_user()
        if not user_info or user_info['role'] != 'admin':
            self.error(403, "权限不足")
            return
        
        try:
            func_id = int(self.get_argument('id'))
            self.func_service.delete_function(func_id)
            self.success(msg="删除成功")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_execute(self):
        user_info = self.get_current_user()
        if not user_info:
            self.error(401, "未登录")
            return
        
        try:
            params = json.loads(self.request.body)
            func_id = params.get('func_id')
            input_params = params.get('params', {})
            
            result, error = self.func_service.execute_function(func_id, input_params, user_info['uid'])
            
            if error:
                self.error(1, error)
            else:
                self.success({'result': result})
        except Exception as e:
            self.error(500, str(e))