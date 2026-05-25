from dao.BaseDao import BaseDao


class UserDao(BaseDao):
    """
    用户相关的数据访问层（DAO）。
    专门负责执行对用户表 (user) 及相关数据表的 SQL 增删改查操作。
    """

    # 元组/Row转字典
    def changeTuple2Dict(self, result):
        """
        工具方法：将数据库返回的 Row 或 Tuple 对象转换为标准的 Python 字典，
        方便上层 Service 和 Controller 调用。
        """
        if not result:
            return None
        user = {
            'uid': result[0],
            'phone': result[1],
            'password': result[2],
            'salt': result[3],
            'nickname': result[4]
        }
        return user

    # 根据手机号查询用户
    def selectUserByPhone(self, phone):
        """
        根据手机号精确查询用户信息
        """
        # 1. 编写 SQL 查询语句，使用 ? 作为占位符防止 SQL 注入
        ## 黑客输入的恶意内容
        # hacker_input = "' OR 1=1 --"
        # # 再次拼接
        # sql = f"SELECT * FROM user WHERE phone = '{hacker_input}'"
        # print(sql)
        # # 输出灾难: SELECT * FROM user WHERE phone = '' OR 1=1 --'

        sql = "select * from user where phone = ?"

        # 2. 获取数据库连接和操作游标
        conn = self.getConnection()
        cur = conn.cursor()
        # 3. 执行 SQL 语句并传入参数（必须是元组格式）
        cur.execute(sql, (phone,))
        # 4. 获取单条记录 (fetchone)
        res = cur.fetchone()
        # 5. 关闭游标和连接，释放数据库资源
        cur.close()
        conn.close()
        # 6. 转换为字典并返回
        return self.changeTuple2Dict(res)

    # 复购率数据分析
    def selectFuGou(self):
        """
        执行复杂的 SQL 聚合查询，统计电商数据的复购率。
        包含多层嵌套查询、分组和条件统计。
        """
        sql = """
        select 
            strftime('%Y', invoicedate) as yr,
            strftime('%m', invoicedate) as mt,
            strftime('%Y-%m', invoicedate) as ym,
            count(case when order_cnt > 1 then 1 else null end) as fugou,
            count(*) as total,
            round(count(case when order_cnt > 1 then 1 else null end) * 1.0 / count(*), 4) as fgl
        from (
            select 
                CustomerId,
                invoicedate,
                count(distinct InvoiceNo) as order_cnt
            from online_retail
            group by strftime('%Y-%m', invoicedate), CustomerId
        ) t1
        group by yr, mt
        order by yr, mt
        """
        conn = self.getConnection()
        cur = conn.cursor()
        cur.execute(sql)
        res_list = cur.fetchall()  # 获取所有满足条件的记录
        cur.close()
        conn.close()

        # 遍历查询结果，组装为 JSON 友好的字典列表
        data = []
        for item in res_list:
            data.append({
                "yr": item[0],  # 年份
                "mt": item[1],  # 月份
                "ym": item[2],  # 年月
                "fugou": item[3],  # 复购人数
                "total": item[4],  # 总人数
                "fgl": item[5]  # 复购率
            })
        return data
