# agents/__init__.py

from .card_agent import CardAgent
from .lore_master_agent import LoreMasterAgent
from tools.memory_tools import RememberTool, RecallTool
from tools.knowledge_tools import AddKnowledgeTool, QueryKnowledgeTool, UpdateKnowledgeTool

# Agent注册表
# 这是一个将Agent名称映射到其类和所需工具的字典。
# 当我们添加新的Agent时，只需在这里注册即可。
AGENT_REGISTRY = {
    "CardAgent": {
        "class": CardAgent,
        "tools": [RememberTool, RecallTool, QueryKnowledgeTool] # CardAgent现在也能查询世界观
    },
    "LoreMasterAgent": {
        "class": LoreMasterAgent,
        "tools": [AddKnowledgeTool, QueryKnowledgeTool, UpdateKnowledgeTool]
    }
}
