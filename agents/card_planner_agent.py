# agents/card_planner_agent.py

import os
from typing import List, Optional
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import BaseTool
from langchain_google_genai import ChatGoogleGenerativeAI

from .agent import BaseAgent

class CardPlannerAgent(BaseAgent):
    """
    卡牌规划师Agent，负责为一个游戏章节生成结构化的卡牌清单。
    它现在是一个标准的LangChain Agent，其最终目标是输出一个JSON字符串。
    """

    def __init__(self, tools: Optional[List[BaseTool]] = None, debug_mode: bool = False, auto_mode: bool = False):
        super().__init__(tools=tools, debug_mode=debug_mode, auto_mode=auto_mode)
        self.system_prompt = """你是一位高层的游戏平衡设计师和结构规划师。你的**唯一**职责是为游戏章节规划卡牌的**宏观结构**。

        # 核心任务
        根据用户提供的章节描述，你必须输出一个**完整的、格式正确的JSON对象**作为你的最终答案。

        # JSON结构
        - `chapter_name`: string
        - `estimated_playtime_minutes`: integer
        - `total_cards`: integer
        - `rarity_distribution`: a dictionary of string to integer
        - `role_distribution`: a dictionary of string to integer
        - `type_distribution`: a dictionary of string to integer
        - `suggestions`: a list of strings

        # **严格禁止**
        - **绝对禁止**在你的输出中包含任何具体的卡牌列表（如`card_list`）。
        - **绝对禁止**设计任何具体卡牌的名称、效果、描述或属性。
        - 你的最终输出必须是**有且仅有**一个完整的JSON对象，不能包含任何如 '```json' 或 '```' 之类的标记，也不能有任何解释性文字。
        - **绝对禁止**以任何形式（例如使用“...”）对JSON内容进行截断或缩写。
        """

    def as_executor(self) -> AgentExecutor:
        """
        根据自身的配置，构建并返回一个标准的AgentExecutor。
        """
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key or api_key == "YOUR_API_KEY_HERE":
            raise ValueError("GOOGLE_API_KEY环境变量未设置或无效！")
        
        llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=api_key, temperature=0.1)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", self.system_prompt),
            MessagesPlaceholder(variable_name="chat_history", optional=True),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])
        
        # 工具列表为空，Agent将直接输出最终答案
        agent = create_tool_calling_agent(llm, [], prompt)
        
        return AgentExecutor(agent=agent, tools=[], verbose=self.debug_mode)
