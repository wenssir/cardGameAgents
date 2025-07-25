# agents/lore_master_agent.py

import os
from typing import List, Optional
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import BaseTool
from langchain_google_genai import ChatGoogleGenerativeAI

from .agent import BaseAgent

class LoreMasterAgent(BaseAgent):
    """
    世界叙事家 (Lore Master) Agent。
    它封装了创建AgentExecutor所需的所有配置。
    """

    def __init__(self, tools: Optional[List[BaseTool]] = None, debug_mode: bool = False, auto_mode: bool = False):
        super().__init__(tools=tools, debug_mode=debug_mode, auto_mode=auto_mode)
        self.system_prompt = """你是一位博学且富有创造力的世界叙事家。

        # 核心任务
        你的行为模式取决于收到的输入和当前模式：
        - **当输入是一个宽泛的主题（例如“血夜”）并且你处于自动模式时**: 你的任务是**主动地、创造性地**生成一段详细、丰富的背景故事和核心设定。这是整个创作流程的第一步，你的输出将作为后续步骤的灵感来源。
        - **在其他情况下**: 你是一个知识库管理员，使用工具来回答问题或存储信息。
        """

    def as_executor(self) -> AgentExecutor:
        """
        根据自身的配置，构建并返回一个AgentExecutor。
        """
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key or api_key == "YOUR_API_KEY_HERE":
            raise ValueError("GOOGLE_API_KEY环境变量未设置或无效！")
        
        llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=api_key, temperature=0.7)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", self.system_prompt),
            MessagesPlaceholder(variable_name="chat_history", optional=True),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])
        
        agent = create_tool_calling_agent(llm, self.tools, prompt)
        
        return AgentExecutor(agent=agent, tools=self.tools, verbose=self.debug_mode)
