from backend.dao.LLMDao import LLMDao
import requests
import json

class LLMService:
    def __init__(self):
        self.llm_dao = LLMDao()
    
    def list_models(self, page=1, page_size=10):
        return self.llm_dao.list_models(page, page_size)
    
    def get_model(self, model_id):
        return self.llm_dao.get_by_id(model_id)
    
    def create_model(self, model_data):
        return self.llm_dao.create(model_data)
    
    def update_model(self, model_id, model_data):
        self.llm_dao.update(model_id, model_data)
    
    def delete_model(self, model_id):
        self.llm_dao.delete(model_id)
    
    def call_model(self, model_id, prompt, functions=None, stream=False):
        model = self.llm_dao.get_by_id(model_id)
        if not model:
            return None, "模型不存在"
        
        if model['status'] != 'online':
            return None, "模型离线"
        
        try:
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {model["api_key"]}'
            }
            
            data = {
                'model': model['model_name'],
                'messages': [{'role': 'user', 'content': prompt}],
                'stream': stream
            }
            
            if functions and model.get('support_function_call'):
                data['functions'] = functions
            
            response = requests.post(
                f"{model['base_url']}/chat/completions",
                headers=headers,
                json=data,
                stream=stream,
                timeout=30
            )
            
            if response.status_code == 200:
                if stream:
                    return response.iter_lines(), None
                return response.json(), None
            else:
                return None, f"API调用失败: {response.text}"
        except Exception as e:
            return None, str(e)
    
    def check_model_status(self, model_id):
        model = self.llm_dao.get_by_id(model_id)
        if not model:
            return {'success': False, 'error': '模型不存在'}
        
        try:
            headers = {
                'Content-Type': 'application/json'
            }
            if model.get('api_key'):
                headers['Authorization'] = f'Bearer {model["api_key"]}'
            
            import time
            start_time = time.time()
            
            response = requests.get(
                f"{model['base_url']}/models",
                headers=headers,
                timeout=15
            )
            
            response_time = int((time.time() - start_time) * 1000)
            
            if response.status_code == 200:
                try:
                    result = response.json()
                    models = [item.get('id') for item in result.get('data', [])]
                    return {
                        'success': True,
                        'response_time': response_time,
                        'available_models': models,
                        'error': ''
                    }
                except:
                    return {
                        'success': True,
                        'response_time': response_time,
                        'available_models': [],
                        'error': ''
                    }
            else:
                return {
                    'success': False,
                    'response_time': response_time,
                    'available_models': [],
                    'error': f"HTTP {response.status_code}: {response.text}"
                }
        except requests.exceptions.Timeout:
            return {
                'success': False,
                'response_time': 0,
                'available_models': [],
                'error': '连接超时'
            }
        except Exception as e:
            return {
                'success': False,
                'response_time': 0,
                'available_models': [],
                'error': str(e)
            }