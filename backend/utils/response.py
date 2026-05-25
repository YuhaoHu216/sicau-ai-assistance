import json

def success(data=None, msg="操作成功"):
    return json.dumps({
        "code": 0,
        "msg": msg,
        "data": data
    }, ensure_ascii=False)

def error(code=1, msg="操作失败"):
    return json.dumps({
        "code": code,
        "msg": msg,
        "data": None
    }, ensure_ascii=False)

def page_result(data, total, page, page_size):
    return json.dumps({
        "code": 0,
        "msg": "操作成功",
        "data": {
            "list": data,
            "total": total,
            "page": page,
            "page_size": page_size
        }
    }, ensure_ascii=False)