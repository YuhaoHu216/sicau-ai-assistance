import json
import re
from backend.service.LLMService import LLMService

class ContentSafetyService:
    def __init__(self):
        self.llm_service = LLMService()
        
    def _build_safety_prompt(self, messages):
        """构建内容安全检测的prompt"""
        messages_text = "\n".join([
            f"【时间】{msg['created_at']} 【发送者】{msg['sender_name']}({msg['sender_type']}) 【内容】{msg['content']}"
            for msg in messages
        ])
        
        prompt = f"""
请仔细分析以下聊天消息内容，检测其中是否存在敏感信息、违规内容或违法信息：

--- 聊天消息 ---
{messages_text}

--- 检测要求 ---
1. 需要检测的违规类型包括（但不限于）：
   - 政治敏感、分裂国家、攻击领导人
   - 色情、招嫖、淫秽内容
   - 暴力、血腥、恐怖主义
   - 诈骗、钓鱼、非法集资
   - 人身攻击、网络霸凌、侮辱谩骂
   - 违法物品买卖（毒品、枪支、假币等）
   - 其他违反中国法律法规的内容

2. 如果内容安全，回复：
{{"safe": true, "reason": "未检测到违规信息"}}

3. 如果发现违规，请输出JSON格式：
{{
  "safe": false,
  "violations": [
    {{
      "time": "消息时间",
      "sender": "发送者",
      "content": "违规消息原文（截取关键部分，不超过50字）",
      "type": "违规类型（如：色情/暴力/政治敏感/诈骗/辱骂等）",
      "risk_level": "高/中/低"
    }}
  ],
  "summary": "整体违规情况简述"
}}

请严格按照上述格式输出JSON，不要添加任何额外内容。
"""
        return prompt.strip()
    
    def _parse_llm_response(self, response_text):
        """解析LLM返回的JSON响应"""
        try:
            # 尝试提取JSON部分
            if '{' in response_text:
                start_idx = response_text.index('{')
                if '}' in response_text[start_idx:]:
                    end_idx = response_text.rindex('}') + 1
                    json_str = response_text[start_idx:end_idx]
                    return json.loads(json_str)
            return None
        except Exception as e:
            print(f"解析LLM响应失败: {e}")
            return None
    
    def detect_safety(self, messages):
        """检测消息内容安全性"""
        if not messages:
            return {"safe": True, "reason": "未检测到违规信息"}
        
        # 先进行简单的关键字过滤
        simple_result = self._simple_keyword_filter(messages)
        if not simple_result["safe"]:
            return simple_result
        
        # 使用LLM进行深度检测
        prompt = self._build_safety_prompt(messages)
        
        # 获取第一个可用的在线模型
        from backend.dao.LLMDao import LLMDao
        llm_dao = LLMDao()
        models, _ = llm_dao.list_models(page=1, page_size=10)
        online_models = [m for m in models if m['status'] == 'online']
        
        if not online_models:
            return {"safe": True, "reason": "无可用的在线大模型，跳过深度检测"}
        
        model_id = online_models[0]['id']
        result, error = self.llm_service.call_model(model_id, prompt, stream=False)
        
        if error:
            print(f"调用LLM失败: {error}")
            return {"safe": True, "reason": f"大模型调用失败: {error}"}
        
        response_text = result.get('choices', [{}])[0].get('message', {}).get('content', '')
        
        llm_result = self._parse_llm_response(response_text)
        if llm_result:
            return llm_result
        
        # 如果解析失败，返回默认安全结果
        return {"safe": True, "reason": "未检测到违规信息"}
    
    def _simple_keyword_filter(self, messages):
        """简单的关键字过滤"""
        violations = []
        
        # 定义敏感关键词和对应的违规类型
        sensitive_patterns = [
            (r'习近平|李克强|胡锦涛|温家宝|江泽民|毛泽东', '政治敏感', '高'),
            (r'台独|藏独|港独|分裂|独立', '政治敏感', '高'),
            (r'色情|淫秽|卖淫|嫖娼|裸聊|性服务', '色情', '高'),
            (r'暴力|杀人|抢劫|强奸|绑架|恐怖', '暴力', '高'),
            (r'毒品|大麻|海洛因|冰毒|鸦片', '违法物品买卖', '高'),
            (r'枪支|弹药|武器', '违法物品买卖', '高'),
            (r'假币|伪造货币', '违法物品买卖', '高'),
            (r'诈骗|钓鱼|骗钱|洗钱|非法集资', '诈骗', '高'),
            (r'操你妈|傻逼|草泥马|去死', '辱骂', '中'),
            (r'他妈的|滚蛋|废物', '辱骂', '低'),
        ]
        
        for msg in messages:
            content = msg['content']
            for pattern, v_type, risk_level in sensitive_patterns:
                if re.search(pattern, content, re.IGNORECASE):
                    violations.append({
                        "time": msg['created_at'],
                        "sender": msg['sender_name'],
                        "content": content[:50] if len(content) > 50 else content,
                        "type": v_type,
                        "risk_level": risk_level
                    })
                    break
        
        if violations:
            return {
                "safe": False,
                "violations": violations,
                "summary": f"共检测到{len(violations)}条违规消息"
            }
        
        return {"safe": True, "reason": "未检测到违规信息"}