import json
from tornado.web import authenticated
from conf.base import BaseHandler
from conf.util import CustomeJsonEncoder
from service.UserService import UserService


class FuGouController(BaseHandler):
    """
    复购率数据接口控制器。
    """
    userService = UserService()

    @authenticated  # Tornado鉴权钩子，要求必须有合法Token才能访问此接口（会自动触发 get_current_user）
    def get(self):
        """
        处理 GET 请求，查询复购率分析数据
        """
        # 1. 调用 Service 层获取复购率统计数据
        data = self.userService.selectFuGou()
        
        # 2. 设置响应头格式为 JSON
        self.set_header("Content-Type", "application/json;charset=utf-8")
        
        # 3. 封装并返回结果
        if data:
            res = {"code": 0, "msg": "查询成功", "data": data}
            # 使用自定义的 CustomeJsonEncoder 解决日期类型无法被 json 序列化的问题
            self.write(json.dumps(res, cls=CustomeJsonEncoder, ensure_ascii=False))
        else:
            res = {"code": 1, "msg": "暂无数据"}
            self.write(json.dumps(res, ensure_ascii=False))

    def post(self):
        """
        拒绝 POST 请求
        """
        res = {"code": 1, "msg": "数据分析接口不支持POST请求"}
        self.write(json.dumps(res, ensure_ascii=False))
