# agents/factory.py

from .card_agent import CardAgent
from .lore_master_agent import LoreMasterAgent
from .card_planner_agent import CardPlannerAgent
from .chief_planner_agent import ChiefPlannerAgent
from ..tools.memory_tools import remember_tool, recall_tool
from ..tools.knowledge_tools import query_knowledge, add_knowledge, update_knowledge

def create_card_agent(debug_mode: bool = False, auto_mode: bool = False) -> CardAgent:
    """实例化并返回一个CardAgent。"""
    tools = [remember_tool, recall_tool, query_knowledge]
    return CardAgent(tools=tools, debug_mode=debug_mode, auto_mode=auto_mode)

def create_lore_master_agent(debug_mode: bool = False, auto_mode: bool = False) -> LoreMasterAgent:
    """实例化并返回一个LoreMasterAgent。"""
    tools = [add_knowledge, query_knowledge, update_knowledge]
    return LoreMasterAgent(tools=tools, debug_mode=debug_mode, auto_mode=auto_mode)

def create_card_planner_agent(debug_mode: bool = False, auto_mode: bool = False) -> CardPlannerAgent:
    """实例化并返回一个CardPlannerAgent。"""
    tools = [query_knowledge]
    return CardPlannerAgent(tools=tools, debug_mode=debug_mode, auto_mode=auto_mode)

def create_chief_planner_agent(debug_mode: bool = False, auto_mode: bool = False) -> ChiefPlannerAgent:
    """实例化并返回一个ChiefPlannerAgent。"""
    # 首席规划师通常不需要工具
    return ChiefPlannerAgent(tools=[], debug_mode=debug_mode, auto_mode=auto_mode)
