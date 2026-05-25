import json
from backend.controller.BaseController import BaseController
from backend.service.AIAnalysisService import AIAnalysisService

class AIAnalysisController(BaseController):
    def initialize(self):
        super().initialize()
        self.analysis_service = AIAnalysisService()
    
    def post(self, action):
        user_info = self.get_current_user()
        if not user_info:
            self.error(401, "未登录")
            return

        if action == 'create_session':
            self.handle_create_session()
        elif action == 'list_sessions':
            self.handle_list_sessions()
        elif action == 'get_session':
            self.handle_get_session()
        elif action == 'delete_session':
            self.handle_delete_session()
        elif action == 'analyze':
            self.handle_analyze()
        elif action == 'ask':
            self.handle_ask()
        else:
            self.error(404, "接口不存在")
    
    def handle_create_session(self):
        try:
            session_id = self.analysis_service.create_session(user_info['uid'])
            self.success({'session_id': session_id}, "创建成功")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_list_sessions(self):
        try:
            page = int(self.get_argument('page', 1))
            page_size = int(self.get_argument('page_size', 10))
            
            sessions, total = self.analysis_service.list_sessions(user_info['uid'], page, page_size)
            self.page_result(sessions, total, page, page_size)
        except Exception as e:
            self.error(500, str(e))
    
    def handle_get_session(self):
        try:
            session_id = int(self.get_argument('id'))
            session = self.analysis_service.get_session(session_id)
            
            if session:
                self.success(session)
            else:
                self.error(1, "会话不存在")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_delete_session(self):
        try:
            session_id = int(self.get_argument('id'))
            self.analysis_service.delete_session(session_id)
            self.success(msg="删除成功")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_analyze(self):
        try:
            params = json.loads(self.request.body)
            session_id = params.get('session_id')
            message = params.get('message')

            result, error = self.analysis_service.analyze(session_id, message, user_info['uid'])

            if error:
                self.error(1, error)
            else:
                self.success(result)
        except Exception as e:
            self.error(500, str(e))

    def handle_ask(self):
        try:
            params = json.loads(self.request.body)
            question = params.get('question', '').strip()

            if not question:
                self.error(400, "问题不能为空")
                return

            user_info = self.get_current_user()
            result = self.analysis_service.ask(question, user_info.get('uid'))

            if result.get('error'):
                self.error(400, result['error'])
            else:
                self.success(result)
        except Exception as e:
            self.error(500, str(e))