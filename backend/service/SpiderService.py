from backend.dao.SpiderDao import SpiderDao
import json

_scheduler = None


def init_scheduler():
    global _scheduler
    if _scheduler is None:
        from backend.spider.scheduler import TaskScheduler
        _scheduler = TaskScheduler.get_instance()
        _scheduler.start()
    return _scheduler


def shutdown_scheduler():
    global _scheduler
    if _scheduler:
        _scheduler.stop()
        _scheduler = None


class SpiderService:
    def __init__(self):
        self.spider_dao = SpiderDao()

    # ==================== 爬虫源管理 ====================

    def list_sources(self, page=1, page_size=10, keyword=None):
        return self.spider_dao.list_sources(page, page_size, keyword)

    def get_source(self, source_id):
        return self.spider_dao.get_source_by_id(source_id)

    def create_source(self, source_data):
        source_id = self.spider_dao.create_source(source_data)
        self.spider_dao.save_source_version(
            source_id, '1.0',
            source_data.get('headers', {}),
            source_data.get('parse_rules', {}),
            is_active=True
        )
        return source_id

    def update_source(self, source_id, source_data):
        self.spider_dao.update_source(source_id, source_data)
        if 'headers' in source_data or 'parse_rules' in source_data:
            source = self.spider_dao.get_source_by_id(source_id)
            if source:
                current_version = source.get('version', '1.0')
                parts = current_version.split('.')
                new_minor = int(parts[-1]) + 1 if len(parts) > 1 else 1
                new_version = '.'.join(parts[:-1] + [str(new_minor)])
                headers = json.loads(source.get('headers', '{}')) if source.get('headers') else {}
                parse_rules = json.loads(source.get('parse_rules', '{}')) if source.get('parse_rules') else {}
                self.spider_dao.save_source_version(source_id, new_version, headers, parse_rules, is_active=True)
                self.spider_dao.update_source(source_id, {'version': new_version})

    def delete_source(self, source_id):
        self.spider_dao.delete_source(source_id)

    def preview_source(self, url, parse_rules, headers=None):
        from backend.spider.parser import RuleParser
        is_valid, errors = RuleParser.validate_rules(parse_rules)
        if not is_valid:
            return False, {'errors': errors}
        return RuleParser.preview(url, parse_rules, headers)

    def save_source_version(self, source_id):
        source = self.spider_dao.get_source_by_id(source_id)
        if not source:
            return None
        current_version = source.get('version', '1.0')
        parts = current_version.split('.')
        new_minor = int(parts[-1]) + 1 if len(parts) > 1 else 1
        new_version = '.'.join(parts[:-1] + [str(new_minor)])
        headers = json.loads(source.get('headers', '{}')) if source.get('headers') else {}
        parse_rules = json.loads(source.get('parse_rules', '{}')) if source.get('parse_rules') else {}
        self.spider_dao.save_source_version(source_id, new_version, headers, parse_rules, is_active=True)
        self.spider_dao.update_source(source_id, {'version': new_version})
        return new_version

    def get_source_versions(self, source_id):
        return self.spider_dao.get_source_versions(source_id)

    def rollback_version(self, source_id, version_id):
        version = self.spider_dao.get_source_version_by_id(version_id)
        if not version or version.get('source_id') != source_id:
            return False
        self.spider_dao.set_active_version(source_id, version_id)
        update_data = {}
        if version.get('headers'):
            update_data['headers'] = version['headers']
        if version.get('parse_rules'):
            update_data['parse_rules'] = version['parse_rules']
        self.spider_dao.update_source(source_id, update_data)
        return True

    def get_sources_simple(self):
        return self.spider_dao.list_sources_simple()

    # ==================== 采集任务管理 ====================

    def create_task(self, task_data):
        task_id = self.spider_dao.create_task(task_data)
        init_scheduler().submit_task(task_id)
        return task_id

    def get_task(self, task_id):
        return self.spider_dao.get_task(task_id)

    def list_tasks(self, page=1, page_size=10, status=None):
        return self.spider_dao.list_tasks(page, page_size, status)

    def update_task(self, task_id, task_data):
        self.spider_dao.update_task(task_id, task_data)

    def pause_task(self, task_id):
        init_scheduler().pause_task(task_id)

    def stop_task(self, task_id):
        init_scheduler().stop_task(task_id)

    def retry_task(self, task_id):
        self.spider_dao.retry_task(task_id)
        init_scheduler().submit_task(task_id)

    def delete_task(self, task_id):
        self.spider_dao.delete_task(task_id)

    # ==================== 新闻信息管理 ====================

    def list_news(self, page=1, page_size=20, keyword=None, source_id=None,
                  date_from=None, date_to=None, title_keyword=None):
        if date_from or date_to or title_keyword:
            return self.spider_dao.list_news_enhanced(
                page, page_size, keyword, source_id, date_from, date_to, title_keyword
            )
        return self.spider_dao.list_news(page, page_size, keyword, source_id)

    def get_news(self, news_id):
        return self.spider_dao.get_news(news_id)

    def create_news(self, news_data):
        return self.spider_dao.create_news(news_data)

    def update_news(self, news_id, news_data):
        self.spider_dao.update_news(news_id, news_data)

    def delete_news(self, news_id):
        self.spider_dao.delete_news(news_id)

    def delete_news_batch(self, news_ids):
        return self.spider_dao.delete_news_batch(news_ids)

    def cleanup_expired_news(self, retention_days):
        return self.spider_dao.cleanup_news_by_retention(retention_days)
