from backend.dao.AIAnalysisDao import AIAnalysisDao
from backend.service.LLMService import LLMService
from backend.service.FunctionCallService import FunctionCallService
import json
import sqlite3
import os
import re

DB_PATH = os.path.join(os.path.dirname(__file__), "../ai_chat.db")

class AIAnalysisService:
    def __init__(self):
        self.analysis_dao = AIAnalysisDao()
        self.llm_service = LLMService()
        self.func_service = FunctionCallService()

        self.table_schemas = {
            'user': {
                'columns': ['uid', 'phone', 'nickname', 'role', 'avatar', 'created_at', 'updated_at'],
                'description': '用户表 - 包含用户ID(uid)、手机号(phone)、昵称(nickname)、角色(role)、头像(avatar)、创建时间(created_at)、更新时间(updated_at)'
            }
        }

    def create_session(self, user_id):
        return self.analysis_dao.create_session(user_id)

    def get_session(self, session_id):
        return self.analysis_dao.get_session(session_id)

    def update_session(self, session_id, context, title=None):
        self.analysis_dao.update_session(session_id, context, title)

    def list_sessions(self, user_id, page=1, page_size=10):
        return self.analysis_dao.list_sessions(user_id, page, page_size)

    def delete_session(self, session_id):
        self.analysis_dao.delete_session(session_id)

    def analyze(self, session_id, user_message, user_id=None):
        session = self.analysis_dao.get_session(session_id)
        if not session:
            return None, "会话不存在"

        context = json.loads(session.get('context', '[]'))
        context.append({'role': 'user', 'content': user_message})

        stats_data = self._get_statistics(user_message)

        response = {
            'text': self._generate_analysis_text(user_message, stats_data),
            'chart': self._generate_chart(user_message, stats_data)
        }

        context.append({'role': 'assistant', 'content': json.dumps(response)})
        self.analysis_dao.update_session(session_id, context)

        return response, None

    def ask(self, question, user_id=None):
        try:
            sql = self._generate_sql_from_llm(question)

            if not sql:
                sql = self._generate_sql(question)

            if not sql:
                return {
                    'error': '抱歉，我无法理解您的问题。请尝试询问销售额、订单量、客户数量等相关数据。'
                }

            data, columns = self._execute_sql(sql)

            if not data:
                return {
                    'text': '查询结果为空，没有找到相关数据。',
                    'sql': sql,
                    'chartData': None,
                    'chartType': None
                }

            chart_info = self._analyze_data_for_chart(columns, data, question)

            response_text = self._generate_natural_response(question, data, columns, chart_info)

            return {
                'text': response_text,
                'sql': sql,
                'chartData': chart_info['chartData'],
                'chartType': chart_info['chartType'],
                'columns': columns,
                'data': data[:100]
            }

        except Exception as e:
            return {
                'error': f'查询出错: {str(e)}'
            }

    def _generate_sql_from_llm(self, question):
        try:
            schema_info = self._get_schema_description()

            prompt = f"""你是一个SQL生成专家。请根据用户的问题生成对应的SQL查询语句。

数据库表结构：
{schema_info}

请生成准确的SQL查询语句，只返回SQL语句，不要返回其他内容。
如果无法生成有效的SQL，返回"无法生成"。

用户问题：{question}

SQL："""

            response, error = self.llm_service.call_model(1, prompt)

            if error:
                print(f"[AIAnalysis] LLM调用失败: {error}")
                return None

            if isinstance(response, dict) and 'choices' in response:
                content = response['choices'][0]['message'].get('content', '').strip()

                if '无法生成' in content or '抱歉' in content or '无法理解' in content:
                    return None

                sql = self._extract_sql(content)
                return sql

            return None
        except Exception as e:
            print(f"[AIAnalysis] LLM SQL生成异常: {e}")
            return None

    def _extract_sql(self, content):
        content = content.strip()

        if content.startswith('```sql'):
            content = content[5:]
        elif content.startswith('```'):
            content = content[3:]

        if content.endswith('```'):
            content = content[:-3]

        content = content.strip()

        lines = content.split('\n')
        sql_lines = []
        for line in lines:
            line = line.strip()
            if line and not line.startswith('--'):
                sql_lines.append(line)

        return ' '.join(sql_lines) if sql_lines else content

    def _generate_sql(self, question):
        question_lower = question.lower()

        schema_info = self._get_schema_description()

        sql_prompts = {
            '用户总数': {
                'keywords': ['用户总数', '多少用户', '用户数量', '一共有多少用户'],
                'sql': "SELECT COUNT(*) as user_count FROM user WHERE role = 'user'"
            },
            '今日新增': {
                'keywords': ['今日新增', '今天新增', '今日注册'],
                'sql': "SELECT COUNT(*) as today_new_users FROM user WHERE DATE(created_at) = DATE('now') AND role = 'user'"
            },
            '近7天新增': {
                'keywords': ['近7天新增', '最近7天新增', '7天新增'],
                'sql': "SELECT DATE(created_at) as date, COUNT(*) as new_users FROM user WHERE created_at >= DATE('now', '-7 days') AND role = 'user' GROUP BY DATE(created_at) ORDER BY date"
            },
            '近30天新增': {
                'keywords': ['近30天新增', '最近30天新增', '30天新增', '本月新增'],
                'sql': "SELECT DATE(created_at) as date, COUNT(*) as new_users FROM user WHERE created_at >= DATE('now', '-30 days') AND role = 'user' GROUP BY DATE(created_at) ORDER BY date"
            },
            '用户列表': {
                'keywords': ['用户列表', '所有用户', '查看用户'],
                'sql': "SELECT uid, phone, nickname, role, created_at FROM user WHERE role = 'user' ORDER BY created_at DESC"
            },
            '角色分布': {
                'keywords': ['角色分布', '角色统计', '各角色用户数'],
                'sql': "SELECT role, COUNT(*) as user_count FROM user GROUP BY role"
            },
            '管理员': {
                'keywords': ['管理员', 'admin'],
                'sql': "SELECT uid, phone, nickname, role, created_at FROM user WHERE role = 'admin' ORDER BY created_at DESC"
            },
            '最近注册': {
                'keywords': ['最近注册', '最新用户', '最新注册'],
                'sql': "SELECT uid, phone, nickname, role, created_at FROM user WHERE role = 'user' ORDER BY created_at DESC LIMIT 10"
            }
        }

        for intent, config in sql_prompts.items():
            for keyword in config['keywords']:
                if keyword in question_lower:
                    return config['sql']

        if '用户' in question_lower or 'user' in question_lower:
            return sql_prompts['用户列表']['sql']

        return None

    def _get_schema_description(self):
        schemas = []
        for table_name, schema in self.table_schemas.items():
            schemas.append(f"表名: {table_name}, 字段: {', '.join(schema['columns'])}")
        return '\n'.join(schemas)

    def _execute_sql(self, sql):
        try:
            conn = sqlite3.connect(DB_PATH)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(sql)
            rows = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description] if cursor.description else []
            data = [dict(row) for row in rows]
            conn.close()
            return data, columns
        except Exception as e:
            return [], []

    def _analyze_data_for_chart(self, columns, data, question):
        question_lower = question.lower()

        if not data or len(data) == 0:
            return {'chartType': None, 'chartData': None}

        first_row = data[0]
        numeric_columns = [col for col in columns if isinstance(first_row.get(col), (int, float)) and col not in ['product_id', 'customer_id', 'order_id']]

        if len(data) <= 2:
            return {'chartType': None, 'chartData': None}

        if any(word in question_lower for word in ['趋势', '变化', '时间', '日期', '日', '月']):
            date_column = None
            for col in ['date', 'month', 'order_date', 'DATE(order_date)']:
                if col in columns:
                    date_column = col
                    break

            if date_column and numeric_columns:
                primary_numeric = numeric_columns[0]
                return {
                    'chartType': 'line',
                    'chartData': {
                        'xAxis': [row.get(date_column, row.get('date', '')) for row in data],
                        'series': [{
                            'name': primary_numeric,
                            'data': [row.get(primary_numeric, 0) for row in data]
                        }],
                        'title': self._get_chart_title(question)
                    }
                }

        if any(word in question_lower for word in ['地区', '区域', '分布', '占比', '比例']):
            if numeric_columns and len(data) <= 10:
                primary_numeric = numeric_columns[0]
                label_column = [col for col in columns if col not in numeric_columns and col not in ['order_id', 'product_id', 'customer_id']][0] if [col for col in columns if col not in numeric_columns and col not in ['order_id', 'product_id', 'customer_id']] else columns[0]

                return {
                    'chartType': 'pie',
                    'chartData': {
                        'data': [{'name': row.get(label_column, ''), 'value': row.get(primary_numeric, 0)} for row in data],
                        'title': self._get_chart_title(question)
                    }
                }

        if any(word in question_lower for word in ['排名', '排行', '最多', '最高', '排序']):
            if numeric_columns and len(data) > 0:
                primary_numeric = numeric_columns[0]
                label_column = [col for col in columns if col not in numeric_columns][0] if [col for col in columns if col not in numeric_columns] else columns[0]

                return {
                    'chartType': 'bar',
                    'chartData': {
                        'xAxis': [row.get(label_column, '') for row in data[:10]],
                        'series': [{
                            'name': primary_numeric,
                            'data': [row.get(primary_numeric, 0) for row in data[:10]]
                        }],
                        'title': self._get_chart_title(question)
                    }
                }

        if numeric_columns and len(data) <= 6:
            primary_numeric = numeric_columns[0]
            label_column = [col for col in columns if col not in numeric_columns][0] if [col for col in columns if col not in numeric_columns] else columns[0]

            if len(data) <= 3:
                return {
                    'chartType': 'pie',
                    'chartData': {
                        'data': [{'name': row.get(label_column, ''), 'value': row.get(primary_numeric, 0)} for row in data],
                        'title': self._get_chart_title(question)
                    }
                }
            else:
                return {
                    'chartType': 'bar',
                    'chartData': {
                        'xAxis': [row.get(label_column, '') for row in data],
                        'series': [{
                            'name': primary_numeric,
                            'data': [row.get(primary_numeric, 0) for row in data]
                        }],
                        'title': self._get_chart_title(question)
                    }
                }

        return {'chartType': None, 'chartData': None}

    def _get_chart_title(self, question):
        question_lower = question.lower()

        if '用户总数' in question or '多少用户' in question:
            return '用户总数统计'
        elif '新增' in question or '注册' in question:
            if '7天' in question:
                return '近7天新增用户统计'
            elif '30天' in question or '本月' in question:
                return '近30天新增用户统计'
            else:
                return '用户新增统计'
        elif '角色' in question:
            return '用户角色分布'
        elif '列表' in question or '所有用户' in question:
            return '用户列表'
        else:
            return '用户数据统计'

    def _generate_natural_response(self, question, data, columns, chart_info):
        if not data:
            return '查询结果为空，没有找到相关数据。'

        question_lower = question.lower()
        first_row = data[0]

        user_count = first_row.get('user_count') if 'user_count' in first_row else None
        new_users = first_row.get('new_users') if 'new_users' in first_row else None
        today_new = first_row.get('today_new_users') if 'today_new_users' in first_row else None

        count_star = first_row.get('COUNT(*)') if 'COUNT(*)' in first_row else None

        if user_count is not None and len(data) == 1:
            return f"查询结果显示，当前系统共有 {user_count} 个用户。"

        if count_star is not None and len(data) == 1 and len(columns) == 1:
            if 'role' not in columns:
                return f"查询结果显示，当前系统共有 {count_star} 个用户。"

        if today_new is not None:
            return f"查询结果显示，今日新增 {today_new} 个用户。"

        if new_users is not None:
            if len(data) == 1:
                return f"查询结果显示，当天新增 {new_users} 个用户。"
            else:
                total_new = sum(row.get('new_users', 0) for row in data)
                return f"查询结果显示，共新增 {total_new} 个用户，分布在 {len(data)} 天。"

        if any(keyword in question_lower for keyword in ['列表', '所有用户', '查看用户']):
            return f"查询结果显示，共有 {len(data)} 个用户。"

        if 'role' in columns and any(keyword in question_lower for keyword in ['分布', '角色', '占比']):
            return f"查询结果显示，用户角色分布如下：共有 {len(data)} 种角色。"

        if chart_info['chartType']:
            return f"已为您生成{chart_info['chartData'].get('title', '数据')}{chart_info['chartType']}图表，显示了 {len(data)} 条数据记录。"

        return f"查询成功，共找到 {len(data)} 条数据记录。"

    def _get_statistics(self, query):
        mock_stats = {
            'user_count': 1256,
            'message_count': 8934,
            'model_call_count': 3421,
            'function_call_count': 1876,
            'daily_data': [
                {'hour': '00:00', 'count': 120},
                {'hour': '04:00', 'count': 80},
                {'hour': '08:00', 'count': 450},
                {'hour': '12:00', 'count': 680},
                {'hour': '16:00', 'count': 520},
                {'hour': '20:00', 'count': 720}
            ],
            'role_distribution': [
                {'role': 'admin', 'count': 56},
                {'role': 'user', 'count': 1200}
            ]
        }
        return mock_stats

    def _generate_analysis_text(self, query, stats):
        if '用户' in query or '人数' in query:
            return f"当前系统共有 {stats['user_count']} 名用户，其中管理员 {stats['role_distribution'][0]['count']} 人，普通用户 {stats['role_distribution'][1]['count']} 人。"
        elif '消息' in query:
            return f"系统累计消息发送量为 {stats['message_count']} 条。"
        elif '模型' in query or '调用' in query:
            return f"大模型累计调用 {stats['model_call_count']} 次，Function累计执行 {stats['function_call_count']} 次。"
        else:
            return f"数据分析结果：用户总数 {stats['user_count']}，消息总数 {stats['message_count']}，模型调用 {stats['model_call_count']} 次，Function调用 {stats['function_call_count']} 次。"

    def _generate_chart(self, query, stats):
        if '趋势' in query or '变化' in query or '小时' in query:
            return {
                'type': 'line',
                'title': '近24小时消息趋势',
                'xAxis': [item['hour'] for item in stats['daily_data']],
                'series': [{'name': '消息数', 'data': [item['count'] for item in stats['daily_data']]}]
            }
        elif '占比' in query or '分布' in query:
            return {
                'type': 'pie',
                'title': '用户角色分布',
                'data': [{'name': item['role'], 'value': item['count']} for item in stats['role_distribution']]
            }
        else:
            return None