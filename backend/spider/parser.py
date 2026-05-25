import json
import re


class RuleParser:
    @staticmethod
    def validate_rules(rules_json):
        if not rules_json:
            return True, []
        errors = []
        if not isinstance(rules_json, dict):
            return False, ["解析规则必须是JSON对象"]

        valid_types = ('xpath', 'css', 'regex')
        for field, rule in rules_json.items():
            if not isinstance(rule, dict):
                errors.append(f"字段'{field}'的规则必须是对象")
                continue
            rule_type = rule.get('type', '')
            if rule_type not in valid_types:
                errors.append(f"字段'{field}'的type必须是{valid_types}之一，当前为'{rule_type}'")
            if 'value' not in rule:
                errors.append(f"字段'{field}'缺少'value'属性")

        return len(errors) == 0, errors

    @staticmethod
    def preview(url, parse_rules, headers=None):
        import requests
        try:
            req_headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            if headers and isinstance(headers, dict):
                req_headers.update(headers)

            resp = requests.get(url, headers=req_headers, timeout=30,
                                 proxies={'http': None, 'https': None})
            resp.encoding = resp.apparent_encoding or 'utf-8'

            result = RuleParser.extract_fields(resp.text, parse_rules)
            result['_status_code'] = resp.status_code
            result['_url'] = resp.url
            return True, result
        except requests.RequestException as e:
            return False, {'error': str(e)}
        except Exception as e:
            return False, {'error': f"预览失败: {str(e)}"}

    @staticmethod
    def extract_fields(html_content, rules):
        from lxml import html as lxml_html

        if not rules or not isinstance(rules, dict):
            return {}

        tree = lxml_html.fromstring(html_content)
        result = {}

        for field, rule in rules.items():
            if not isinstance(rule, dict):
                continue
            rule_type = rule.get('type', '')
            value = rule.get('value', '')
            if not rule_type or not value:
                continue

            try:
                if rule_type == 'xpath':
                    result[field] = RuleParser._extract_xpath(tree, value)
                elif rule_type == 'css':
                    result[field] = RuleParser._extract_css(tree, value)
                elif rule_type == 'regex':
                    result[field] = RuleParser._extract_regex(html_content, value)
            except Exception as e:
                result[field] = f"[提取失败: {str(e)}]"

        return result

    @staticmethod
    def _extract_xpath(tree, xpath_expr):
        elements = tree.xpath(xpath_expr)
        if not elements:
            return ''
        if isinstance(elements[0], str):
            return '\n'.join(e.strip() for e in elements if e.strip())
        return '\n'.join(
            (e.text_content() if hasattr(e, 'text_content') else str(e)).strip()
            for e in elements
        )

    @staticmethod
    def _extract_css(tree, css_expr):
        elements = tree.cssselect(css_expr)
        if not elements:
            return ''
        return '\n'.join(e.text_content().strip() for e in elements)

    @staticmethod
    def _extract_regex(text, pattern):
        matches = re.findall(pattern, text, re.DOTALL)
        if not matches:
            return ''
        if isinstance(matches[0], tuple):
            return '\n'.join(matches[0])
        return '\n'.join(m.strip() for m in matches if m.strip())
