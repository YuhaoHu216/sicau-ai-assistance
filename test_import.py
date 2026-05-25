import sys
sys.path.insert(0, 'd:/课程平台作业/26实训/sicau智能对话系统')

try:
    from backend.service.AIAnalysisService import AIAnalysisService
    service = AIAnalysisService()
    print("AIAnalysisService 导入成功")
    print("LLM Service:", service.llm_service)
except Exception as e:
    print(f"导入失败: {e}")
    import traceback
    traceback.print_exc()
