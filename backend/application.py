import sys
import os

try:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
except NameError:
    sys.path.insert(0, os.getcwd())

if __name__ == "__main__":
    print("=== 启动后端服务器 ===")
    
    from tornado.web import Application, URLSpec
    
    print("导入控制器...")
    from backend.controller.UserController import UserController
    from backend.controller.LLMController import LLMController
    from backend.controller.DigitalEmployeeController import DigitalEmployeeController
    from backend.controller.ChatController import ChatController
    from backend.controller.FunctionCallController import FunctionCallController
    from backend.controller.SpiderController import SpiderController
    from backend.controller.AIAnalysisController import AIAnalysisController
    from backend.controller.ContentSafetyController import ContentSafetyController
    print("控制器导入完成")
    
    handlers = [
        URLSpec("/api/user/(.*)", UserController),
        URLSpec("/api/llm/(.*)", LLMController),
        URLSpec("/api/de/(.*)", DigitalEmployeeController),
        URLSpec("/api/chat/(.*)", ChatController),
        URLSpec("/api/function/(.*)", FunctionCallController),
        URLSpec("/api/spider/(.*)", SpiderController),
        URLSpec("/api/analysis/(.*)", AIAnalysisController),
        URLSpec("/api/safety/(.*)", ContentSafetyController),
    ]
    
    settings = {
        "debug": True,
        "cookie_secret": "ai_chat_system_secret_key",
        "login_url": "/api/user/login",
        "compress_response": True,
    }
    
    app = Application(handlers, **settings)
    
    try:
        from backend.service.SpiderService import init_scheduler
        init_scheduler()
        print("爬虫调度器已启动")
    except Exception as e:
        print(f"爬虫调度器启动失败（Crawl4AI可能未安装）: {e}")

    import tornado.ioloop
    port = 8889
    app.listen(port)
    print(f"Server is running on http://localhost:{port}")
    tornado.ioloop.IOLoop.current().start()