from tornado.web import Application, URLSpec
from conf.base import EnterHandler, NotLoginHandler
from conf.config import settings
from controller.LoginController import LoginController
from controller.FuGouController import FuGouController

# 路由分发列表（类似 Django 的 urls.py）
# 将不同的 URL 路径映射到对应的 Controller 处理器上
handlers = [
    URLSpec("/", EnterHandler),  # 默认首页，测试服务是否启动
    URLSpec("/login", LoginController),  # 处理登录请求
    URLSpec("/fugou", FuGouController),  # 处理复购率查询请求
    URLSpec("/not_login", NotLoginHandler)  # 处理未登录的重定向
]

# 创建应用实例
# 将路由表和配置文件(settings) 注入到 Tornado 应用中
app = Application(handlers, **settings)
