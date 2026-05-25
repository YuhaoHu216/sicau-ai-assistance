import json
from backend.controller.BaseController import BaseController
from backend.service.LLMService import LLMService

class LLMController(BaseController):
    def initialize(self):
        super().initialize()
        self.llm_service = LLMService()
    
    def post(self, action):
        user_info = self.get_current_user()
        if not user_info or user_info['role'] != 'admin':
            self.error(403, "权限不足")
            return
        
        if action == 'list':
            self.handle_list()
        elif action == 'create':
            self.handle_create()
        elif action == 'update':
            self.handle_update()
        elif action == 'delete':
            self.handle_delete()
        elif action == 'get':
            self.handle_get()
        elif action == 'check_status':
            self.handle_check_status()
        else:
            self.error(404, "接口不存在")
    
    def handle_list(self):
        try:
            page = int(self.get_argument('page', 1))
            page_size = int(self.get_argument('page_size', 10))
            
            models, total = self.llm_service.list_models(page, page_size)
            self.page_result(models, total, page, page_size)
        except Exception as e:
            self.error(500, str(e))
    
    def handle_get(self):
        try:
            model_id = int(self.get_argument('id'))
            model = self.llm_service.get_model(model_id)
            
            if model:
                self.success(model)
            else:
                self.error(1, "模型不存在")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_create(self):
        try:
            params = json.loads(self.request.body)
            model_id = self.llm_service.create_model(params)
            
            if model_id:
                self.success({'id': model_id}, "创建成功")
            else:
                self.error(1, "创建失败")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_update(self):
        try:
            params = json.loads(self.request.body)
            model_id = params.get('id')
            
            if not model_id:
                self.error(1, "缺少模型ID")
                return
            
            del params['id']
            self.llm_service.update_model(model_id, params)
            self.success(msg="更新成功")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_delete(self):
        try:
            model_id = int(self.get_argument('id'))
            self.llm_service.delete_model(model_id)
            self.success(msg="删除成功")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_check_status(self):
        try:
            model_id = int(self.get_argument('id'))
            result = self.llm_service.check_model_status(model_id)
            self.success(result)
        except Exception as e:
            self.error(500, str(e))