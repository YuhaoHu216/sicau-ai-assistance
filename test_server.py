import sys
import os
sys.path.insert(0, os.getcwd())

try:
    from backend.controller.UserController import UserController
    print("UserController imported successfully")
except Exception as e:
    print(f"Error importing UserController: {e}")

try:
    import tornado.ioloop
    print("tornado.ioloop imported")
except Exception as e:
    print(f"Error importing tornado.ioloop: {e}")

try:
    from tornado.web import Application, URLSpec
    print("Application and URLSpec imported")
except Exception as e:
    print(f"Error importing Application/URLSpec: {e}")

try:
    handlers = [
        URLSpec("/api/user/(.*)", UserController),
    ]
    app = Application(handlers, debug=True)
    print("Application created successfully")
    
    port = 8888
    app.listen(port)
    print(f"Server listening on port {port}")
    
    tornado.ioloop.IOLoop.current().start()
except Exception as e:
    print(f"Error running server: {e}")
    import traceback
    traceback.print_exc()