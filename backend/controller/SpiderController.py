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
        elif action == 'source_preview':
            self.handle_source_preview()
        elif action == 'source_version_save':
            self.handle_source_version_save()
        elif action == 'source_versions':
            self.handle_source_versions()
        elif action == 'source_version_rollback':
            self.handle_source_version_rollback()
        elif action == 'sources_simple':
            self.handle_sources_simple()
        elif action == 'task_create':
            self.handle_task_create()
        elif action == 'task_list':
            self.handle_task_list()
        elif action == 'task_get':
            self.handle_task_get()
        elif action == 'task_pause':
            self.handle_task_pause()
        elif action == 'task_stop':
            self.handle_task_stop()
        elif action == 'task_retry':
            self.handle_task_retry()
        elif action == 'task_delete':
            self.handle_task_delete()
        elif action == 'news_list':
            self.handle_news_list()
        elif action == 'news_get':
            self.handle_news_get()
        elif action == 'news_create':
            self.handle_news_create()
        elif action == 'news_update':
            self.handle_news_update()
        elif action == 'news_delete':
            self.handle_news_delete()
        elif action == 'news_delete_batch':
            self.handle_news_delete_batch()
        else:
            self.error(404, "接口不存在")

    # ==================== 爬虫源基础 CRUD ====================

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

    # ==================== 爬虫源版本管理 ====================

    def handle_source_preview(self):
        try:
            params = json.loads(self.request.body)
            url = params.get('url', '')
            parse_rules = params.get('parse_rules', {})
            headers = params.get('headers', None)

            if not url:
                self.error(1, "缺少测试URL")
                return

            success, result = self.spider_service.preview_source(url, parse_rules, headers)
            if success:
                self.success(result, "预览成功")
            else:
                self.error(1, result.get('errors', result.get('error', '预览失败')))
        except Exception as e:
            self.error(500, str(e))

    def handle_source_version_save(self):
        try:
            params = json.loads(self.request.body)
            source_id = params.get('source_id')

            if not source_id:
                self.error(1, "缺少source_id")
                return

            version = self.spider_service.save_source_version(source_id)
            self.success({'version': version}, "版本保存成功")
        except Exception as e:
            self.error(500, str(e))

    def handle_source_versions(self):
        try:
            source_id = int(self.get_argument('source_id'))
            versions = self.spider_service.get_source_versions(source_id)
            self.success(versions)
        except Exception as e:
            self.error(500, str(e))

    def handle_source_version_rollback(self):
        try:
            params = json.loads(self.request.body)
            source_id = params.get('source_id')
            version_id = params.get('version_id')

            if not source_id or not version_id:
                self.error(1, "缺少参数")
                return

            result = self.spider_service.rollback_version(source_id, version_id)
            if result:
                self.success(msg="版本回滚成功")
            else:
                self.error(1, "版本回滚失败")
        except Exception as e:
            self.error(500, str(e))

    def handle_sources_simple(self):
        try:
            sources = self.spider_service.get_sources_simple()
            self.success(sources)
        except Exception as e:
            self.error(500, str(e))

    # ==================== 采集任务 ====================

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

    def handle_task_pause(self):
        try:
            params = json.loads(self.request.body)
            task_id = params.get('task_id')

            if not task_id:
                self.error(1, "缺少task_id")
                return

            self.spider_service.pause_task(task_id)
            self.success(msg="任务已暂停")
        except Exception as e:
            self.error(500, str(e))

    def handle_task_stop(self):
        try:
            params = json.loads(self.request.body)
            task_id = params.get('task_id')

            if not task_id:
                self.error(1, "缺少task_id")
                return

            self.spider_service.stop_task(task_id)
            self.success(msg="任务已终止")
        except Exception as e:
            self.error(500, str(e))

    def handle_task_retry(self):
        try:
            params = json.loads(self.request.body)
            task_id = params.get('task_id')

            if not task_id:
                self.error(1, "缺少task_id")
                return

            self.spider_service.retry_task(task_id)
            self.success(msg="任务已重新加入队列")
        except Exception as e:
            self.error(500, str(e))

    def handle_task_delete(self):
        try:
            params = json.loads(self.request.body)
            task_id = params.get('task_id')

            if not task_id:
                self.error(1, "缺少task_id")
                return

            self.spider_service.delete_task(task_id)
            self.success(msg="任务已删除")
        except Exception as e:
            self.error(500, str(e))

    # ==================== 新闻管理 ====================

    def handle_news_list(self):
        try:
            page = int(self.get_argument('page', 1))
            page_size = int(self.get_argument('page_size', 20))
            keyword = self.get_argument('keyword', None)
            source_id = self.get_argument('source_id', None)
            date_from = self.get_argument('date_from', None)
            date_to = self.get_argument('date_to', None)
            title_keyword = self.get_argument('title_keyword', None)

            news, total = self.spider_service.list_news(
                page, page_size, keyword, source_id, date_from, date_to, title_keyword
            )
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

    def handle_news_create(self):
        try:
            params = json.loads(self.request.body)
            news_id = self.spider_service.create_news(params)
            if news_id:
                self.success({'id': news_id}, "创建成功")
            else:
                self.error(1, "创建失败")
        except Exception as e:
            self.error(500, str(e))

    def handle_news_update(self):
        try:
            params = json.loads(self.request.body)
            news_id = params.get('id')

            if not news_id:
                self.error(1, "缺少ID")
                return

            del params['id']
            self.spider_service.update_news(news_id, params)
            self.success(msg="更新成功")
        except Exception as e:
            self.error(500, str(e))

    def handle_news_delete(self):
        try:
            params = json.loads(self.request.body)
            news_id = params.get('id')

            if not news_id:
                self.error(1, "缺少ID")
                return

            self.spider_service.delete_news(news_id)
            self.success(msg="删除成功")
        except Exception as e:
            self.error(500, str(e))

    def handle_news_delete_batch(self):
        try:
            params = json.loads(self.request.body)
            news_ids = params.get('ids', [])

            if not news_ids:
                self.error(1, "缺少ids")
                return

            deleted = self.spider_service.delete_news_batch(news_ids)
            self.success({'deleted': deleted}, f"成功删除{deleted}条新闻")
        except Exception as e:
            self.error(500, str(e))
