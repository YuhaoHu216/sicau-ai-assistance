import tornado
from tornado.httpserver import HTTPServer
from tornado.options import define, parse_command_line, options
from application import app

# 定义启动端口，默认8000
define("port", default=8000, help="运行端口", type=int)


def main():
    """
    项目的主入口函数，负责启动 Tornado Web 服务器
    """
    # 解析命令行参数，允许通过命令行覆盖默认配置 (如 python main.py --port=8080)
    parse_command_line()
    print(f"Tornado AI实训服务启动，端口：{options.port}")
    
    # 将 application.py 中定义的 app 实例挂载到 HTTP 服务器上
    server = HTTPServer(app)
    # 绑定监听端口
    server.bind(options.port)
    # 启动 1 个进程 (如果是多进程环境可以填 0 或大于 1 的数)
    server.start(1)
    
    # 启动事件循环，使程序保持运行并持续监听 HTTP 请求
    tornado.ioloop.IOLoop.current().start()


if __name__ == '__main__':
    main()
