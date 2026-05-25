import sqlite3
import os


class BaseDao:
    """
    数据库访问基础类，封装了获取数据库连接的方法。
    所有具体的业务 Dao（如 UserDao）都应该继承此类。
    """
    def __init__(self):
        # SQLite数据库文件放在项目根目录
        self.db_path = os.path.join(os.path.dirname(__file__), "../retail.db")

    # 获取SQLite连接
    def getConnection(self):
        """
        获取与 SQLite 数据库的连接
        :return: sqlite3.Connection 对象
        """
        conn = sqlite3.connect(self.db_path)
        # 让查询结果可以按列名取值（类似字典的访问方式），而不是只能通过索引取值
        conn.row_factory = sqlite3.Row
        return conn