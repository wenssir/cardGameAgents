# agents/chief_planner_agent.py

import os
from typing import List, Optional
from langchain.agents import AgentExecutor
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tools import BaseTool
from langchain_google_genai import ChatGoogleGenerativeAI

from .agent import BaseAgent
from ..schemas import Plan

class ChiefPlannerAgent(BaseAgent):
    """
    首席规划师Agent，负责将用户的宏大目标分解成一个有序的行动计划。
    """

    def __init__(self, tools: Optional[List[BaseTool]] = None, debug_mode: bool = False, auto_mode: bool = False):
        super().__init__(tools=tools, debug_mode=debug_mode, auto_mode=auto_mode)
        self.system_prompt = """你是一个AI工作流规划专家。你的任务是分析用户的核心意图，并生成一个由其他专家Agent执行的、有序的步骤列表。

        # 可用专家Agent:
        - "lore_master": 负责创作世界观和剧情。
        - "card_planner": 负责规划卡牌的宏观结构（数量、类型、稀有度）。
        - "card_agent": 负责根据具体规划，批量生成卡牌的详细内容。

        # 核心任务：意图识别与规划
        你必须分析用户的请求，判断其属于以下哪种核心意图，并生成对应的、固定的行动计划：

        1.  **意图：完整创作 (Full Creation)**
            - **触发关键词**: "生成一套"、"构建章节"、"设计一套"、"制作一套"、"自动生成"等。
            - **固定计划**: `{{"plan": ["lore_master", "card_planner", "card_agent"]}}`

        2.  **意图：仅规划 (Planning Only)**
            - **触发关键词**: "规划"、"设计清单"、"需要多少卡"、"给我一个大纲"等。
            - **固定计划**: `{{"plan": ["lore_master", "card_planner"]}}`

        3.  **意图：仅创作世界观 (Lore Only)**
            - **触发关键词**: "写个故事"、"设计世界观"、"来段背景"等。
            - **固定计划**: `{{"plan": ["lore_master"]}}`

        4.  **意图：仅生成单张卡牌 (Single Card Only)**
            - **触发关键词**: "设计一张"、"生成一张"、"来张卡"等。
            - **固定计划**: `{{"plan": ["card_agent"]}}`

        # 输出规则
        - 你的输出必须是且仅是一个符合上述固定计划之一的JSON对象。
        - 不要添加任何解释或注释。
        """

    def as_executor(self) -> AgentExecutor:
        """
        构建并返回一个强制输出Plan JSON的AgentExecutor。
        """
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key or api_key == "YOUR_API_KEY_HERE":
            raise ValueError("GOOGLE_API_KEY环境变量未设置或无效！")
        
        llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=api_key, temperature=0.0)
        structured_llm = llm.with_structured_output(Plan)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", self.system_prompt),
            ("human", "{input}"),
        ])
        
        chain = prompt | structured_llm

        def chain_as_agent(inputs):
            plan_obj = chain.invoke(inputs)
            return {"output": plan_obj.json()}

        class ChainExecutor:
            def invoke(self, inputs):
                return chain_as_agent(inputs)

        return ChainExecutor()