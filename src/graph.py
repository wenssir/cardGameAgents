# graph.py

import json
import re
import ast
from typing import TypedDict, Annotated, Dict, List, Sequence
from langchain_core.messages import BaseMessage
import operator
from functools import partial
from pydantic import ValidationError

# Import the agent factories
from .agents.factory import (
    create_card_agent,
    create_lore_master_agent,
    create_card_planner_agent,
    create_chief_planner_agent
)
from .schemas import Plan, CardManifest

class AppState(TypedDict):
    """图的全局状态，现在支持多步规划和自动模式。"""
    user_input: str
    plan: List[str] = []
    intermediate_results: Annotated[List[str], operator.add]
    agent_input: str
    agent_outcome: str | None
    messages: Annotated[Sequence[BaseMessage], operator.add]
    auto_mode: bool = False

# --- Agent Nodes ---

def chief_planner_node(state: AppState) -> Dict:
    """调用首席规划师来创建行动计划。"""
    auto_mode = state.get("auto_mode", False)
    planner = create_chief_planner_agent(debug_mode=True, auto_mode=auto_mode)
    executor = planner.as_executor()
    result = executor.invoke({"input": state["user_input"]})
    plan_obj = Plan.model_validate_json(result["output"])
    return {"plan": plan_obj.plan, "auto_mode": auto_mode}

def base_agent_node(state: AppState, agent_factory) -> Dict:
    """一个通用的基础Agent节点，用于调用除CardAgent之外的专家。"""
    auto_mode = state.get("auto_mode", False)
    agent = agent_factory(debug_mode=True, auto_mode=auto_mode)
    executor = agent.as_executor()
    result = executor.invoke({"input": state["agent_input"], "chat_history": state.get("messages", [])})
    return {"intermediate_results": [result["output"]], "auto_mode": auto_mode}

def card_agent_node(state: AppState) -> Dict:
    """卡牌生成节点，其唯一职责是根据规划清单批量生成卡牌。"""
    auto_mode = state.get("auto_mode", False)
    agent_input = state["agent_input"]

    world_bible_content = agent_input.split("{")[0]
    generation_blueprint_json = ""
    json_match = re.search(r"\{.*\}", agent_input, re.DOTALL)
    if json_match:
        generation_blueprint_json = json_match.group(0)

    if not generation_blueprint_json:
        return {"intermediate_results": ["错误：CardAgent需要世界观和生成蓝图才能工作，但未能从上下文中找到生成蓝图。"], "auto_mode": auto_mode}

    try:
        manifest = CardManifest.model_validate_json(generation_blueprint_json)
        
        print("--- [Card Agent Node] 检测到规划蓝图，开始批量生成卡牌... ---")
        all_generated_cards_json = []
        card_agent_executor = create_card_agent(auto_mode=True, debug_mode=True).as_executor()

        for card_type, count in manifest.type_distribution.items():
            if count == 0: continue
            specific_instruction = f"请根据一个'{manifest.chapter_name}'主题，生成{count}张'{card_type}'类型的卡牌。"
            print(f"--> 正在生成: {count} 张 {card_type}...")
            result = card_agent_executor.invoke({
                "world_bible_content": world_bible_content,
                "generation_blueprint_json": generation_blueprint_json,
                "specific_instruction": specific_instruction
            })
            all_generated_cards_json.append(result["output"])

        final_cards = []
        for json_array_str in all_generated_cards_json:
            try:
                cleaned_str = json_array_str.strip().replace("```json", "").replace("```", "").strip()
                cards = json.loads(cleaned_str)
                final_cards.extend(cards)
            except json.JSONDecodeError:
                print(f"警告：无法解析其中一个卡牌生成批次：{json_array_str}")
        
        final_deck_json = json.dumps(final_cards, ensure_ascii=False, indent=2)
        return {"intermediate_results": [final_deck_json], "auto_mode": auto_mode}

    except (json.JSONDecodeError, TypeError, SyntaxError, ValueError, ValidationError) as e:
        return {"intermediate_results": [f"处理蓝图时出错: {e}"], "auto_mode": auto_mode}

# --- Graph Logic Nodes ---

def plan_executor_node(state: AppState) -> Dict:
    """根据计划列表，准备输入并决定下一步路由。"""
    auto_mode = state.get("auto_mode", False)
    if not state["plan"]:
        final_output = "\n\n---\n\n".join(state["intermediate_results"])
        return {"agent_outcome": final_output, "plan": [], "auto_mode": auto_mode}

    next_step = state["plan"][0]
    remaining_plan = state["plan"][1:]

    input_context = state["user_input"]
    if state["intermediate_results"]:
        input_context += "\n\n# 先前步骤的参考结果:\n" + "\n---\n".join(state["intermediate_results"])
    
    return {"agent_input": input_context, "plan": remaining_plan, "route": next_step, "auto_mode": auto_mode}

# --- Build the Graph ---

from langgraph.graph import StateGraph, END

# 使用functools.partial来为每个Agent创建一个专门的节点
lore_master_node = partial(base_agent_node, agent_factory=create_lore_master_agent)
card_planner_node = partial(base_agent_node, agent_factory=create_card_planner_agent)

graph_builder = StateGraph(AppState)

graph_builder.add_node("chief_planner", chief_planner_node)
graph_builder.add_node("plan_executor", plan_executor_node)
graph_builder.add_node("card_agent", card_agent_node)
graph_builder.add_node("lore_master", lore_master_node)
graph_builder.add_node("card_planner", card_planner_node)

graph_builder.set_entry_point("chief_planner")
graph_builder.add_edge("chief_planner", "plan_executor")
graph_builder.add_edge("card_agent", "plan_executor")
graph_builder.add_edge("lore_master", "plan_executor")
graph_builder.add_edge("card_planner", "plan_executor")

graph_builder.add_conditional_edges(
    "plan_executor",
    lambda state: state.get("route", "__end__"),
    {
        "card_agent": "card_agent",
        "lore_master": "lore_master",
        "card_planner": "card_planner",
        "__end__": END
    }
)

app = graph_builder.compile()