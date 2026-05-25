from backend.dao.DigitalEmployeeDao import DigitalEmployeeDao
from backend.service.LLMService import LLMService
import json

class DigitalEmployeeService:
    def __init__(self):
        self.de_dao = DigitalEmployeeDao()
        self.llm_service = LLMService()
    
    def list_de(self, page=1, page_size=10, type_=None):
        des, total = self.de_dao.list_de(page, page_size, type_)
        
        from backend.dao.FunctionCallDao import FunctionCallDao
        func_dao = FunctionCallDao()
        
        for de in des:
            de_id = de['id']
            # 获取数字员工关联的工具
            de_functions = func_dao.get_functions_by_de_id(de_id)
            de['function_ids'] = [func['id'] for func in de_functions]
            # 解析大模型ID列表
            de['llm_model_ids'] = json.loads(de.get('llm_model_ids', '[]'))
        
        return des, total
    
    def get_de(self, de_id):
        return self.de_dao.get_by_id(de_id)
    
    def create_de(self, de_data):
        function_ids = de_data.pop('function_ids', None)
        de_id = self.de_dao.create(de_data)
        
        if function_ids and de_id:
            import json
            func_ids = json.loads(function_ids)
            self.de_dao.save_function_relation(de_id, func_ids)
        
        return de_id
    
    def update_de(self, de_id, de_data):
        function_ids = de_data.pop('function_ids', None)
        self.de_dao.update(de_id, de_data)
        
        if function_ids:
            import json
            func_ids = json.loads(function_ids)
            self.de_dao.save_function_relation(de_id, func_ids)
    
    def delete_de(self, de_id):
        self.de_dao.delete(de_id)
    
    def save_prompt_version(self, de_id, version, prompt, is_active=False):
        self.de_dao.save_prompt_version(de_id, version, prompt, is_active)
    
    def get_prompt_versions(self, de_id):
        return self.de_dao.get_prompt_versions(de_id)
    
    def chat_with_de(self, de_id, user_message, user_id=None):
        de = self.de_dao.get_by_id(de_id)
        if not de:
            return None, "数字员工不存在"
        
        print(f"[DEBUG] 数字员工信息: {de.get('name')}, ID: {de_id}")
        
        # 首先尝试直接配置的大模型
        model_ids = json.loads(de.get('llm_model_ids', '[]'))
        print(f"[DEBUG] 直接配置的大模型ID: {model_ids}")
        
        # 如果没有直接配置，尝试通过关联的工具获取大模型
        if not model_ids:
            from backend.dao.FunctionCallDao import FunctionCallDao
            
            func_dao = FunctionCallDao()
            
            # 获取数字员工关联的工具
            de_functions = func_dao.get_functions_by_de_id(de_id)
            print(f"[DEBUG] 关联的工具数量: {len(de_functions)}")
            
            for func in de_functions:
                # 首先获取 llm_model_ids 列表中的大模型
                func_model_ids = json.loads(func.get('llm_model_ids', '[]'))
                print(f"[DEBUG] 工具 {func.get('name')} 关联的大模型列表: {func_model_ids}")
                
                # 如果 llm_model_ids 为空，检查 llm_model_id 单个字段
                if not func_model_ids:
                    single_model_id = func.get('llm_model_id')
                    print(f"[DEBUG] 工具 {func.get('name')} 的 llm_model_id: {single_model_id}")
                    if single_model_id:
                        func_model_ids = [single_model_id]
                
                if func_model_ids:
                    model_ids = func_model_ids
                    break
        
        if not model_ids:
            print("[DEBUG] 未找到可用的大模型")
            return None, "未配置大模型"
        
        print(f"[DEBUG] 选中大模型ID: {model_ids[0]}")
        
        model_id = model_ids[0]
        prompt = f"{de['prompt']}\n\n用户问：{user_message}"
        
        response, error = self.llm_service.call_model(model_id, prompt)
        if error:
            return None, error
        
        if isinstance(response, dict) and 'choices' in response:
            content = response['choices'][0]['message'].get('content', '')
            return content, None
        
        return str(response), None