import tornado
from tornado.httpserver import HTTPServer
from tornado.options import define, parse_command_line, options
from backend.application import app

define("port", default=8000, help="运行端口", type=int)

def main():
    parse_command_line()
    print(f"Tornado AI智能对话系统服务启动，端口：{options.port}")
    
    server = HTTPServer(app)
    server.bind(options.port)
    server.start(1)
    
    tornado.ioloop.IOLoop.current().start()

if __name__ == '__main__':
    main()