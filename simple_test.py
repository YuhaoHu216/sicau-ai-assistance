import tornado
import tornado.web
import tornado.ioloop

print(f"Tornado version: {tornado.version}")

class MainHandler(tornado.web.RequestHandler):
    def get(self):
        self.write("Hello, Tornado!")

if __name__ == "__main__":
    print("Starting simple server...")
    app = tornado.web.Application([(r"/", MainHandler)])
    app.listen(8889)
    print("Server running on http://localhost:8889")
    tornado.ioloop.IOLoop.current().start()