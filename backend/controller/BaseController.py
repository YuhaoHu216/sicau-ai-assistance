import json
from tornado.web import RequestHandler
from backend.service.UserService import UserService

class BaseController(RequestHandler):
    def initialize(self):
        self.user_service = UserService()
    
    def set_default_headers(self):
        self.set_header("Access-Control-Allow-Origin", "*")
        self.set_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.set_header("Access-Control-Allow-Headers", "Content-Type, Authorization, token")
        self.set_header("Content-Type", "application/json;charset=utf-8")
    
    def options(self, *args, **kwargs):
        self.set_status(200)
        self.finish()
    
    def get_current_user(self):
        token = self.request.headers.get('token') or self.get_argument('token', None)
        if token:
            return self.user_service.get_user_info(token)
        return None
    
    def success(self, data=None, msg="操作成功"):
        self.write(json.dumps({
            "code": 0,
            "msg": msg,
            "data": data
        }, ensure_ascii=False))
    
    def error(self, code=1, msg="操作失败"):
        self.write(json.dumps({
            "code": code,
            "msg": msg,
            "data": None
        }, ensure_ascii=False))
    
    def page_result(self, data, total, page, page_size):
        self.write(json.dumps({
            "code": 0,
            "msg": "操作成功",
            "data": {
                "list": data,
                "total": total,
                "page": page,
                "page_size": page_size
            }
        }, ensure_ascii=False))