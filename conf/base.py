import json
from tornado.web import RequestHandler
from service.UserService import UserService


class BaseHandler(RequestHandler):
    """
    基础 Handler，所有的 Controller 都应该继承这个类。
    这里封装了全局的跨域处理、异常捕获和登录验证逻辑。
    """
    userService = UserService()

    #跨域全局请求头
    def set_default_headers(self):
        """
        设置全局跨域响应头，允许前端跨域访问接口
        """
        self.set_header("Access-Control-Allow-Origin", "*")  # 允许所有域名跨域
        self.set_header("Access-Control-Allow-Headers", "*")
        self.set_header("Access-Control-Allow-Methods", "POST,GET,OPTIONS")
        self.set_header("Access-Control-Allow-Credentials", "true")
        self.set_header("Access-Control-Max-Age", "10000")
        self.set_header("Access-Control-Expose-Headers", "*")

    # 处理预检OPTIONS请求
    def options(self):
        """
        处理浏览器在发送复杂请求（如 POST + JSON）前发起的 OPTIONS 预检请求
        """
        pass

    # Tornado登录认证钩子 @authenticated 依赖此方法
    def get_current_user(self):
        """
        重写 Tornado 的获取当前用户方法，用于 @authenticated 装饰器进行鉴权。
        每次请求带 @authenticated 的接口时，Tornado 会自动调用此方法。
        """
        # 从 HTTP 请求头中获取 token
        token = self.request.headers.get("token")
        
        # 兼容处理：如果请求头里没有 token，尝试从 URL 参数中获取
        if not token:
            token = self.get_argument("token", None)
            
        # 校验 token 的合法性，并获取用户信息
        user_info = self.userService.checkToken(token)
        return user_info  # 返回非空值代表登录有效，返回 None 代表未登录或 token 伪造

    # 全局异常404/500返回JSON
    def write_error(self, status_code, **kwargs):
        """
        全局异常处理，拦截 Tornado 默认的 HTML 报错页面，统一返回 JSON 格式
        """
        self.set_header("Content-Type", "application/json;charset=utf-8")
        if status_code == 404:
            res = {"code": 404, "msg": "404 接口不存在"}
        elif status_code == 500:
            res = {"code": 500, "msg": "服务器内部错误"}
        else:
            res = {"code": status_code, "msg": "请求异常"}
        self.write(json.dumps(res, ensure_ascii=False))


# 首页默认处理器
class EnterHandler(BaseHandler):
    """
    用于测试服务是否正常运行的简单接口
    """
    def get(self):
        self.write("Tornado AI实训项目 服务已启动")

# 未登录统一处理接口
class NotLoginHandler(BaseHandler):
    """
    当前端请求带 @authenticated 的接口，但未携带 Token 或 Token 无效时，
    Tornado 会重定向到这里。这里统一返回 JSON 格式的 401 未登录提示。
    """
    def get(self):
        self.set_header("Content-Type", "application/json;charset=utf-8")
        res = {"code": 401, "msg": "未登录或Token无效，请重新登录"}
        self.write(json.dumps(res, ensure_ascii=False))

    def post(self):
        self.get()
