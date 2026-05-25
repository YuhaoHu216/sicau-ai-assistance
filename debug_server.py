import sys
import os
import traceback

try:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
except NameError:
    sys.path.insert(0, os.getcwd())

print("=== 启动后端服务器 ===")

try:
    from tornado.web import Application, URLSpec
    print("tornado.web 导入成功")
    
    from backend.controller.UserController import UserController
    from backend.controller.LLMController import LLMController
    from backend.controller.DigitalEmployeeController import DigitalEmployeeController
    from backend.controller.ChatController import ChatController
    from backend.controller.FunctionCallController import FunctionCallController
    from backend.controller.SpiderController import SpiderController
    from backend.controller.AIAnalysisController import AIAnalysisController
    print("所有控制器导入成功")
    
    handlers = [
        URLSpec("/api/user/(.*)", UserController),
        URLSpec("/api/llm/(.*)", LLMController),
        URLSpec("/api/de/(.*)", DigitalEmployeeController),
        URLSpec("/api/chat/(.*)", ChatController),
        URLSpec("/api/function/(.*)", FunctionCallController),
        URLSpec("/api/spider/(.*)", SpiderController),
        URLSpec("/api/analysis/(.*)", AIAnalysisController),
    ]
    print("路由配置完成")
    
    settings = {
        "debug": True,
        "cookie_secret": "ai_chat_system_secret_key",
        "login_url": "/api/user/login",
        "compress_response": True,
    }
    print("设置配置完成")
    
    app = Application(handlers, **settings)
    print("应用实例创建成功")
    
    import tornado.ioloop
    port = 8889
    app.listen(port)
    print(f"服务器监听端口: {port}")
    print(f"Server is running on http://localhost:{port}")
    
    tornado.ioloop.IOLoop.current().start()
    
except Exception as e:
    print(f"启动失败: {e}")
    traceback.print_exc()