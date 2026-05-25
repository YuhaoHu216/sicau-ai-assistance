# -*- coding: utf-8 -*-
print("测试打印功能")

try:
    import sys
    print(f"Python版本: {sys.version}")
    
    import os
    print(f"当前目录: {os.getcwd()}")
    
    # 测试导入tornado
    import tornado
    print(f"Tornado版本: {tornado.version}")
    
    # 测试导入控制器
    from backend.controller.UserController import UserController
    print("UserController导入成功")
    
except Exception as e:
    print(f"错误: {e}")
    import traceback
    traceback.print_exc()