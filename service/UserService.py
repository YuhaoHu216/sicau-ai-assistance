from conf.util import MD5Util, JWTUtil
from dao.UserDao import UserDao


class UserService:
    """
    用户业务逻辑层（Service）。
    处理核心的业务规则（如登录校验、Token 生成与验证），
    起到承上（Controller）启下（Dao）的作用。
    """
    # 单例模式，确保全局只有一个 UserService 实例，节约内存开销
    __instance = None

    def __new__(cls, *args, **kwargs):
        if not cls.__instance:
            cls.__instance = object.__new__(cls)
        return cls.__instance

    def __init__(self):
        self.userDao = UserDao()

    # 登录业务核心逻辑
    def login(self, phone, password):
        """
        验证用户登录
        :param phone: 手机号
        :param password: 明文密码
        :return: 登录成功返回JWT Token，失败返回None
        """
        # 1. 从数据库中查询该手机号对应的用户信息
        user = self.userDao.selectUserByPhone(phone)
        if not user:
            return None  # 用户不存在
        
        # 2. 密码校验：将用户输入的明文密码结合数据库的盐值，进行 10 次 MD5 加密
        pwd = MD5Util.md5Password(password, user['salt'], 10)
        
        # 3. 对比计算出的密文与数据库中存储的密文是否一致
        if pwd != user['password']:
            return None  # 密码错误
        
        # 4. 校验通过，生成并返回 JWT 身份令牌
        return JWTUtil.createJWT(phone, user['password'])

    # 查询复购率业务
    def selectFuGou(self):
        """
        直接调用 DAO 层获取数据，
        如果在真实业务中，这里可能会增加缓存或数据二次处理的逻辑。
        """
        return self.userDao.selectFuGou()

    # Token校验核心逻辑
    def checkToken(self, token):
        """
        校验 JWT Token 是否合法，供 Tornado 的 @authenticated 鉴权机制调用
        """
        print(f"DEBUG: 接收到的 token = {token}")
        if not token:
            print("DEBUG: token 为空")
            return None  # 未携带 Token
            
        # 1. 解析 Token 获取其中的手机号标识
        phone = JWTUtil.getPhone(token)
        print(f"DEBUG: 解析出的 phone = {phone}")
        if not phone:
            return None  # Token 格式损坏
            
        # 2. 确保数据库中仍存在该用户
        user = self.userDao.selectUserByPhone(phone)
        if not user:
            print("DEBUG: 数据库中未找到该用户")
            return None
            
        # 3. 使用用户密码作为密钥，验证 Token 的签名和过期时间
        payload = JWTUtil.verifyJWT(token, user['password'])
        print(f"DEBUG: 验证签名后的 payload = {payload}")
        
        # 验证通过则返回用户信息对象，否则返回 None
        return user if payload else None
