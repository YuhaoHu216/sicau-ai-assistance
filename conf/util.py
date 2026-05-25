import decimal
import hashlib
import json
import jwt
from datetime import datetime, timedelta


class MD5Util:
    """
    MD5 加密工具类，用于对用户密码进行加密，防止数据库泄露导致密码明文被盗
    """
    @staticmethod
    def md5Str(raw_str):
        # 基础 MD5 摘要算法
        m = hashlib.md5()
        m.update(raw_str.encode('utf-8'))
        return m.hexdigest()

    @staticmethod
    def md5Password(password, salt, count=10):
        # 密码加盐多次哈希，增加破解难度 (密码 + 盐值，循环 count 次)
        for _ in range(count):
            password = MD5Util.md5Str(password + salt)
        return password


class JWTUtil:
    """
    JWT (JSON Web Token) 工具类，用于生成和解析身份令牌。
    实现了无状态登录认证的核心逻辑。
    """
    @staticmethod
    def createJWT(phone, secret, expire=3600 * 24):
        # 创建包含用户标识（手机号）和过期时间的载荷
        payload = {
            'phone': phone,
            'exp': datetime.utcnow() + timedelta(seconds=expire)
        }
        # 使用用户的密码作为签名密钥生成 Token
        token = jwt.encode(payload, secret, algorithm='HS256')
        return token

    @staticmethod
    def getPhone(token):
        # 仅解析 Token 获取载荷内容，不验证签名是否合法
        try:
            payload = jwt.decode(token, options={'verify_signature': False}, algorithms=['HS256'])
            return payload['phone']
        except Exception:
            return None

    @staticmethod
    def verifyJWT(token, secret):
        # 使用密钥验证 Token 签名是否合法且未过期
        try:
            payload = jwt.decode(token, secret, algorithms=['HS256'])
            return payload
        except Exception:
            return None


# 解决SQLite Decimal、日期序列化问题
class CustomeJsonEncoder(json.JSONEncoder):
    """
    自定义 JSON 编码器。
    Python 默认的 json.dumps 无法序列化 datetime 和 Decimal 类型。
    """
    def default(self, obj):
        if isinstance(obj, datetime):
            return obj.strftime('%Y-%m-%d %H:%M:%S')  # 日期转字符串
        elif isinstance(obj, bytes):
            return str(obj, encoding='utf-8')
        elif isinstance(obj, decimal.Decimal):
            return float(obj)
        else:
            return super(CustomeJsonEncoder, self).default(obj)
