import re
from backend.spider.parser import RuleParser


class CrawlEngine:
    def __init__(self, use_headless=True):
        self.use_headless = use_headless
        self._crawler = None
        if use_headless:
            self._init_crawl4ai()

    def _init_crawl4ai(self):
        try:
            from crawl4ai import AsyncWebCrawler
            self._crawler = AsyncWebCrawler
        except ImportError:
            self.use_headless = False

    async def crawl_url(self, url, parse_rules, headers, keyword, max_count, timeout):
        if self.use_headless and self._crawler:
            return await self._crawl_with_headless(url, parse_rules, headers, keyword, max_count, timeout)
        return await self._crawl_with_requests(url, parse_rules, headers, keyword, max_count, timeout)

    async def _crawl_with_headless(self, url, parse_rules, headers, keyword, max_count, timeout):
        import asyncio

        req_headers = {}
        if headers and isinstance(headers, dict):
            req_headers.update(headers)

        results = []
        async with self._crawler() as crawler:
            result = await asyncio.wait_for(
                crawler.arun(url=url, headers=req_headers),
                timeout=timeout
            )

            if result and result.markdown:
                content = result.markdown
                title = self._extract_title_from_markdown(content)
                results.append({
                    'title': title or url,
                    'content': content,
                    'raw_content': result.html or content,
                    'source_url': url
                })

        if parse_rules and isinstance(parse_rules, dict) and results:
            self._apply_rules_to_results(results, parse_rules)

        return results

    async def _crawl_with_requests(self, url, parse_rules, headers, keyword, max_count, timeout):
        import requests

        req_headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        if headers and isinstance(headers, dict):
            req_headers.update(headers)

        resp = requests.get(url, headers=req_headers, timeout=timeout,
                            proxies={'http': None, 'https': None})
        resp.encoding = resp.apparent_encoding or 'utf-8'

        extracted = {}
        if parse_rules and isinstance(parse_rules, dict):
            extracted = RuleParser.extract_fields(resp.text, parse_rules)

        title = extracted.get('title', '') or self._extract_title_from_html(resp.text)
        content = extracted.get('content', '') or self._clean_html(resp.text)
        raw_content = resp.text

        results = [{
            'title': title or url,
            'content': self._html_to_markdown(content),
            'raw_content': raw_content,
            'source_url': str(resp.url)
        }]

        return results

    def _apply_rules_to_results(self, results, parse_rules):
        pass

    def _extract_title_from_markdown(self, markdown_text):
        match = re.search(r'^#\s+(.+)$', markdown_text, re.MULTILINE)
        if match:
            return match.group(1).strip()
        return ''

    def _extract_title_from_html(self, html_text):
        match = re.search(r'<title[^>]*>(.*?)</title>', html_text, re.IGNORECASE | re.DOTALL)
        if match:
            return match.group(1).strip()
        match = re.search(r'<h1[^>]*>(.*?)</h1>', html_text, re.IGNORECASE | re.DOTALL)
        if match:
            return re.sub(r'<[^>]+>', '', match.group(1)).strip()
        return ''

    def _clean_html(self, html_text):
        for tag in ['script', 'style', 'nav', 'footer', 'header', 'aside', 'iframe']:
            html_text = re.sub(
                rf'<{tag}[^>]*>.*?</{tag}>', '', html_text,
                flags=re.IGNORECASE | re.DOTALL
            )

        html_text = re.sub(r'<[^>]+>', '\n', html_text)
        html_text = re.sub(r'\n{3,}', '\n\n', html_text)
        html_text = re.sub(r'[ \t]{2,}', ' ', html_text)

        lines = [line.strip() for line in html_text.split('\n')]
        lines = [line for line in lines if line]
        return '\n\n'.join(lines)

    def _html_to_markdown(self, text):
        text = re.sub(r'#{1,6}\s+', lambda m: m.group(), text)
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        return '\n\n'.join(paragraphs)
