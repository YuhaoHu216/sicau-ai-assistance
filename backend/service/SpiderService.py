from backend.dao.SpiderDao import SpiderDao
import json
import time
import random

class SpiderService:
    def __init__(self):
        self.spider_dao = SpiderDao()
    
    def list_sources(self, page=1, page_size=10, keyword=None):
        return self.spider_dao.list_sources(page, page_size, keyword)
    
    def get_source(self, source_id):
        return self.spider_dao.get_source_by_id(source_id)
    
    def create_source(self, source_data):
        return self.spider_dao.create_source(source_data)
    
    def update_source(self, source_id, source_data):
        self.spider_dao.update_source(source_id, source_data)
    
    def delete_source(self, source_id):
        self.spider_dao.delete_source(source_id)
    
    def create_task(self, task_data):
        task_id = self.spider_dao.create_task(task_data)
        self._execute_task(task_id)
        return task_id
    
    def get_task(self, task_id):
        return self.spider_dao.get_task(task_id)
    
    def list_tasks(self, page=1, page_size=10, status=None):
        return self.spider_dao.list_tasks(page, page_size, status)
    
    def update_task(self, task_id, task_data):
        self.spider_dao.update_task(task_id, task_data)
    
    def _execute_task(self, task_id):
        self.spider_dao.update_task(task_id, {'status': 'running'})
        
        try:
            task = self.spider_dao.get_task(task_id)
            source = self.spider_dao.get_source_by_id(task['spider_source_id'])
            
            parse_rules = json.loads(source.get('parse_rules', '{}'))
            
            for i in range(task['max_count']):
                progress = int((i + 1) / task['max_count'] * 100)
                self.spider_dao.update_task(task_id, {'progress': progress})
                
                news_title = f"测试新闻标题 {i + 1}"
                news_content = f"这是第 {i + 1} 条测试新闻的内容，模拟爬虫采集的数据。"
                
                self.spider_dao.create_news({
                    'title': news_title,
                    'content': news_content,
                    'raw_content': news_content,
                    'source_url': f"{source['target_url']}/article/{i + 1}",
                    'crawl_task_id': task_id,
                    'spider_source_id': source['id']
                })
                
                time.sleep(0.5)
            
            self.spider_dao.update_task(task_id, {
                'status': 'completed',
                'progress': 100,
                'result_count': task['max_count'],
                'completed_at': 'CURRENT_TIMESTAMP'
            })
        except Exception as e:
            self.spider_dao.update_task(task_id, {
                'status': 'failed',
                'error_message': str(e)
            })
    
    def list_news(self, page=1, page_size=20, keyword=None, source_id=None):
        return self.spider_dao.list_news(page, page_size, keyword, source_id)
    
    def get_news(self, news_id):
        return self.spider_dao.get_news(news_id)