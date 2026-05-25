import json
from backend.controller.BaseController import BaseController
from backend.service.SpiderService import SpiderService

class SpiderController(BaseController):
    def initialize(self):
        super().initialize()
        self.spider_service = SpiderService()
    
    def post(self, action):
        user_info = self.get_current_user()
        if not user_info or user_info['role'] != 'admin':
            self.error(403, "权限不足")
            return
        
        if action == 'source_list':
            self.handle_source_list()
        elif action == 'source_get':
            self.handle_source_get()
        elif action == 'source_create':
            self.handle_source_create()
        elif action == 'source_update':
            self.handle_source_update()
        elif action == 'source_delete':
            self.handle_source_delete()
        elif action == 'task_create':
            self.handle_task_create()
        elif action == 'task_list':
            self.handle_task_list()
        elif action == 'task_get':
            self.handle_task_get()
        elif action == 'news_list':
            self.handle_news_list()
        elif action == 'news_get':
            self.handle_news_get()
        else:
            self.error(404, "接口不存在")
    
    def handle_source_list(self):
        try:
            page = int(self.get_argument('page', 1))
            page_size = int(self.get_argument('page_size', 10))
            keyword = self.get_argument('keyword', None)
            
            sources, total = self.spider_service.list_sources(page, page_size, keyword)
            self.page_result(sources, total, page, page_size)
        except Exception as e:
            self.error(500, str(e))
    
    def handle_source_get(self):
        try:
            source_id = int(self.get_argument('id'))
            source = self.spider_service.get_source(source_id)
            
            if source:
                self.success(source)
            else:
                self.error(1, "爬虫源不存在")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_source_create(self):
        try:
            params = json.loads(self.request.body)
            params['created_by'] = self.get_current_user()['uid']
            source_id = self.spider_service.create_source(params)
            
            if source_id:
                self.success({'id': source_id}, "创建成功")
            else:
                self.error(1, "创建失败")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_source_update(self):
        try:
            params = json.loads(self.request.body)
            source_id = params.get('id')
            
            if not source_id:
                self.error(1, "缺少ID")
                return
            
            del params['id']
            self.spider_service.update_source(source_id, params)
            self.success(msg="更新成功")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_source_delete(self):
        try:
            source_id = int(self.get_argument('id'))
            self.spider_service.delete_source(source_id)
            self.success(msg="删除成功")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_task_create(self):
        try:
            params = json.loads(self.request.body)
            params['created_by'] = self.get_current_user()['uid']
            task_id = self.spider_service.create_task(params)
            
            if task_id:
                self.success({'task_id': task_id}, "任务创建成功")
            else:
                self.error(1, "任务创建失败")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_task_list(self):
        try:
            page = int(self.get_argument('page', 1))
            page_size = int(self.get_argument('page_size', 10))
            status = self.get_argument('status', None)
            
            tasks, total = self.spider_service.list_tasks(page, page_size, status)
            self.page_result(tasks, total, page, page_size)
        except Exception as e:
            self.error(500, str(e))
    
    def handle_task_get(self):
        try:
            task_id = int(self.get_argument('id'))
            task = self.spider_service.get_task(task_id)
            
            if task:
                self.success(task)
            else:
                self.error(1, "任务不存在")
        except Exception as e:
            self.error(500, str(e))
    
    def handle_news_list(self):
        try:
            page = int(self.get_argument('page', 1))
            page_size = int(self.get_argument('page_size', 20))
            keyword = self.get_argument('keyword', None)
            source_id = self.get_argument('source_id', None)
            
            news, total = self.spider_service.list_news(page, page_size, keyword, source_id)
            self.page_result(news, total, page, page_size)
        except Exception as e:
            self.error(500, str(e))
    
    def handle_news_get(self):
        try:
            news_id = int(self.get_argument('id'))
            news = self.spider_service.get_news(news_id)
            
            if news:
                self.success(news)
            else:
                self.error(1, "新闻不存在")
        except Exception as e:
            self.error(500, str(e))