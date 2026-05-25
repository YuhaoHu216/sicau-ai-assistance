# 智能问答通讯系统 (SICAU)

## 项目概述

智能问答通讯系统，支持单聊、群聊、数字员工、大模型接入、Function Call、爬虫数据采集、AI智能分析等功能。项目拆分为**用户端、管理端、后台**三个独立子项目。

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端框架 | Python Tornado |
| ORM/数据库 | SQLAlchemy + SQLite3 |
| 前端框架 | Vue 3 + Vite |
| UI 组件库 | Element Plus |
| 图表 | ECharts |
| HTTP 客户端 | Axios |
| 路由 | Vue Router |

## 项目结构

```
sicau智能对话系统/
├── 需求文档.md                     # 项目需求文档
├── requirements.txt                # Python 依赖 (tornado, sqlalchemy, requests, python-dateutil)
│
├── backend/                        # 【当前主后端】Tornado 后端服务 (端口 8889)
│   ├── main.py                     # 服务入口
│   ├── application.py              # 路由注册 (8个Controller, /api/* 前缀)
│   ├── ai_chat.db                  # SQLite 数据库文件
│   ├── conf/                       # 配置 (已有空目录，待补充)
│   ├── controller/                 # 控制器层 (处理请求/响应)
│   │   ├── BaseController.py       # 基础控制器
│   │   ├── UserController.py       # 用户 (登录/注册/信息)
│   │   ├── ChatController.py       # 聊天 (单聊/群聊/消息)
│   │   ├── LLMController.py        # 大模型管理
│   │   ├── DigitalEmployeeController.py  # 数字员工管理
│   │   ├── FunctionCallController.py     # Function Call 配置
│   │   ├── SpiderController.py     # 爬虫源/采集任务
│   │   ├── AIAnalysisController.py # AI 智能分析
│   │   └── ContentSafetyController.py    # 内容安全审查
│   ├── dao/                        # 数据访问层
│   │   ├── BaseDao.py, UserDao.py, ChatDao.py, FriendDao.py
│   │   ├── LLMDao.py, DigitalEmployeeDao.py, FunctionCallDao.py
│   │   ├── SpiderDao.py, AIAnalysisDao.py
│   ├── service/                    # 业务逻辑层
│   │   ├── UserService.py, ChatService.py, FriendService.py
│   │   ├── LLMService.py, DigitalEmployeeService.py, FunctionCallService.py
│   │   ├── SpiderService.py, AIAnalysisService.py, ContentSafetyService.py
│   ├── model/db_init.py            # 数据库表初始化 (user, llm_model, digital_employee, function_call,
│   │                               #   chat_session, message, spider_source, crawl_task, news_info, 等)
│   ├── function_calls/             # Function Call 实现 (空目录，待补充)
│   ├── spider/                     # 爬虫模块 (空目录，待补充)
│   └── utils/                      # 工具模块
│       ├── crypto.py               # 加密工具
│       ├── logger.py               # 日志
│       └── response.py             # 统一响应格式
│
├── admin_front/                    # 管理端前端 (Vue3 + Vite + Element Plus, 端口 3001)
│   ├── vite.config.js              # Vite 配置，/api 代理到 localhost:8889
│   ├── src/
│   │   ├── main.js                 # 入口
│   │   ├── App.vue                 # 根组件
│   │   ├── api/index.js            # API 封装
│   │   ├── router/index.js         # 路由配置
│   │   └── views/                  # 页面
│   │       ├── Login.vue           # 登录
│   │       ├── Dashboard.vue       # 仪表盘
│   │       ├── DataScreen.vue      # 数据大屏
│   │       ├── LLM.vue             # 大模型管理
│   │       ├── DigitalEmployee.vue # 数字员工管理
│   │       ├── FunctionCall.vue    # 工具/Function管理
│   │       ├── Spider.vue          # 爬虫源管理
│   │       ├── ChatManagement.vue  # 聊天信息管理
│   │       ├── ContentSafety.vue   # 内容安全
│   │       ├── Analysis.vue        # AI 智能分析
│   │       ├── News.vue            # 新闻信息管理
│   │       └── Users.vue           # 用户管理
│
├── user_front/                     # 用户端前端 (Vue3 + Vite + Element Plus)
│   ├── vite.config.js              # Vite 配置，/api 代理到 localhost:8889
│   ├── src/
│   │   ├── main.js, App.vue, api/index.js, router/index.js
│   │   └── views/
│   │       ├── Login.vue           # 登录
│   │       ├── Register.vue        # 注册
│   │       ├── Chat.vue            # 聊天 (单聊/群聊)
│   │       ├── Contacts.vue        # 联系人
│   │       ├── DigitalEmployees.vue # 数字员工列表
│   │       ├── Groups.vue          # 群组
│   │       ├── Analysis.vue        # AI 智能分析
│   │       ├── News.vue            # 新闻浏览
│   │       └── Settings.vue        # 个人设置
│
├── main.py                         # [旧版] Tornado 入口 (端口 8000, 简单路由)
├── application.py                  # [旧版] 路由映射 (/login, /fugou)
├── controller/                     # [旧版] LoginController, FuGouController
├── dao/                            # [旧版] BaseDao, UserDao
├── service/                        # [旧版] UserService
├── conf/                           # [旧版] base.py, config.py, util.py
├── db_init.py                      # 数据库初始化脚本
│
├── test_*.py                       # 各类测试脚本
├── add_llm_fields.py               # 大模型字段迁移脚本
├── check_llm_data.py               # 数据检查脚本
├── create_friend_table.py          # 好友表创建脚本
├── update_admin_pwd.py             # 管理员密码更新
└── start_backend.bat / .ps1       # 启动脚本
```

## 启动方式

- **后端**: `cd backend && python main.py` (端口 8889) 或直接 `python backend/application.py`
- **管理端前端**: `cd admin_front && npm run dev` (端口 3001, 自动代理到 8889)
- **用户端前端**: `cd user_front && npm run dev`

## 关键说明

1. 注意区分新旧代码：根目录的 `main.py`、`application.py`、`controller/`、`dao/`、`service/`、`conf/` 是旧版代码（只有简单的登录和复购率查询）。当前主版本在 `backend/` 目录下。
2. 数据库文件 `backend/ai_chat.db`，表结构定义在 `backend/model/db_init.py` 中。
3. `backend/conf/`、`backend/function_calls/`、`backend/spider/` 目前为空目录，待实现。
4. 前端使用 `@/` 路径别名指向 `src/` 目录。
5. API 路径均以 `/api/` 为前缀，前端通过 Vite proxy 转发到后端。
