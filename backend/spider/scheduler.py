import threading
import time
import asyncio
import json
import traceback
from backend.dao.SpiderDao import SpiderDao
from backend.spider.engine import CrawlEngine


class TaskScheduler:
    _instance = None
    _lock = threading.Lock()

    def __init__(self):
        self.spider_dao = SpiderDao()
        self.engine = CrawlEngine()
        self.running_tasks = {}
        self.stop_flags = {}
        self.max_concurrent = 10
        self._scheduler_thread = None
        self._running = False

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    def start(self):
        if self._running:
            return
        self._running = True
        self._scheduler_thread = threading.Thread(target=self._loop, daemon=True)
        self._scheduler_thread.start()

    def stop(self):
        self._running = False
        for task_id, event in self.stop_flags.items():
            event.set()

    def _loop(self):
        while self._running:
            try:
                self._process_queue()
            except Exception:
                traceback.print_exc()
            time.sleep(2)

    def _process_queue(self):
        running_count = self.spider_dao.count_running_tasks()
        if running_count >= self.max_concurrent:
            return

        available_slots = self.max_concurrent - running_count
        for _ in range(available_slots):
            task = self.spider_dao.get_next_queued_task()
            if not task:
                break
            self.submit_task(task['id'])

    def submit_task(self, task_id):
        stop_event = threading.Event()
        with self._lock:
            self.stop_flags[task_id] = stop_event

        thread = threading.Thread(target=self._execute_single_task, args=(task_id, stop_event), daemon=True)
        with self._lock:
            self.running_tasks[task_id] = thread
        thread.start()

    def pause_task(self, task_id):
        with self._lock:
            if task_id in self.stop_flags:
                self.stop_flags[task_id].set()
        self.spider_dao.pause_task(task_id)

    def stop_task(self, task_id):
        with self._lock:
            if task_id in self.stop_flags:
                self.stop_flags[task_id].set()
        self.spider_dao.stop_task(task_id)

    def _execute_single_task(self, task_id, stop_event):
        try:
            self.spider_dao.update_task(task_id, {'status': 'running'})

            task = self.spider_dao.get_task(task_id)
            if not task:
                return

            source = self.spider_dao.get_source_by_id(task['spider_source_id'])
            if not source:
                self.spider_dao.update_task(task_id, {
                    'status': 'failed',
                    'error_message': '爬虫源不存在'
                })
                return

            parse_rules = {}
            if source.get('parse_rules'):
                try:
                    parse_rules = json.loads(source['parse_rules'])
                except json.JSONDecodeError:
                    pass

            headers = {}
            if source.get('headers'):
                try:
                    headers = json.loads(source['headers'])
                except json.JSONDecodeError:
                    pass

            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                results = loop.run_until_complete(
                    self.engine.crawl_url(
                        url=source['target_url'],
                        parse_rules=parse_rules,
                        headers=headers,
                        keyword=task.get('keyword'),
                        max_count=task.get('max_count', 10),
                        timeout=task.get('timeout', 300)
                    )
                )
            finally:
                loop.close()

            result_count = 0
            max_count = task.get('max_count', 10)

            for item in results:
                if stop_event.is_set():
                    return
                if result_count >= max_count:
                    break

                self.spider_dao.create_news({
                    'title': item.get('title', ''),
                    'content': item.get('content', ''),
                    'raw_content': item.get('raw_content', ''),
                    'source_url': item.get('source_url', ''),
                    'crawl_task_id': task_id,
                    'spider_source_id': source['id']
                })
                result_count += 1

                progress = int(result_count / max_count * 100)
                self.spider_dao.update_task(task_id, {
                    'progress': progress,
                    'result_count': result_count
                })

            self.spider_dao.update_task(task_id, {
                'status': 'completed',
                'progress': 100,
                'result_count': result_count,
                'completed_at': 'CURRENT_TIMESTAMP'
            })

        except Exception as e:
            traceback.print_exc()
            self.spider_dao.update_task(task_id, {
                'status': 'failed',
                'error_message': str(e)
            })
        finally:
            with self._lock:
                self.running_tasks.pop(task_id, None)
                self.stop_flags.pop(task_id, None)
