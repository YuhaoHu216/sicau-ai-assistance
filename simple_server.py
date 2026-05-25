import tornado.ioloop
import tornado.web

class MainHandler(tornado.web.RequestHandler):
    def get(self):
        self.write("Hello, Tornado!")

if __name__ == "__main__":
    print("Starting simple server...")
    app = tornado.web.Application([
        (r"/", MainHandler),
    ])
    app.listen(8888)
    print("Server running on http://localhost:8888")
    tornado.ioloop.IOLoop.current().start()