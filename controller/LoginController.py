import json
from tornado.web import authenticated
from conf.base import BaseHandler
from conf.util import CustomeJsonEncoder
from service.UserService import UserService


class LoginController(BaseHandler):
    """
    登录接口控制器。负责接收客户端的登录请求，处理参数并返回响应结果。
    """
    userService = UserService()

    def get(self):
        """
        处理 GET 请求，提示用户登录接口应该使用 POST
        """
        res = {"code": 1, "msg": "登录接口不支持GET请求"}
        self.write(json.dumps(res, ensure_ascii=False))

    def post(self):
        """
        处理 POST 请求，用于用户登录验证
        """
        try:
            # 1. 获取并解析客户端传递的 JSON 格式请求体
            params = json.loads(self.request.body)
            phone = params.get("phone")
            pwd = params.get("password")
            
            # 2. 调用 Service 层进行登录业务处理
            token = self.userService.login(phone, pwd)

            # 3. 设置响应头，声明返回的数据格式为 JSON
            self.set_header("Content-Type", "application/json;charset=utf-8")
            
            # 4. 根据业务处理结果返回对应的数据
            if token:
                # 登录成功，将生成的 Token 放入响应头中返回给前端
                self.set_header("token", token)
                res = {"code": 0, "msg": "登录成功"}
            else:
                # 登录失败
                res = {"code": 1, "msg": "手机号或密码错误"}
                
            self.write(json.dumps(res, ensure_ascii=False))
        except Exception as e:
            # 捕获 JSON 解析错误或缺少参数等异常
            print(f"Login Error: {e}")  # 打印具体的异常信息，方便调试
            res = {"code": 500, "msg": "参数格式错误"}
            self.write(json.dumps(res, ensure_ascii=False))
