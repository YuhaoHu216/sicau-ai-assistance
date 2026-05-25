import os
settings = {
    "debug":True,
    "cookie_secret":"123456",
    "login_url":"/login",
    "static_path":os.path.join(os.path.dirname(__file__), "./static"),
    "static_url_prefix":"/static",
    "compress_response":True,#开启
}