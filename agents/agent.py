# agents/agent.py

from abc import ABC, abstractmethod
from typing import List, Optional

# 假设您的ToolInterface定义在 'tools.tools'
# 如果路径不同，请相应修改
from tools.tools import ToolInterface
from chat.chat_session import ChatSession

class AgentInterface(ABC):
    """Agent接口，定义所有Agent必须实现的核心方法。"""

    @abstractmethod
    def run(self, user_input: str) -> str:
        """
        运行Agent的核心逻辑。

        Args:
            user_input: 用户的初始输入或指令。

        Returns:
            Agent执行后得出的最终结果字符串。
        """
        pass

    @abstractmethod
    def get_scratchpad(self) -> List[str]:
        """返回Agent内部暂存器（思考过程）的内容。"""
        pass

class BaseAgent(AgentInterface):
    """
    一个基础Agent类，提供了通用的结构和初始化方法。
    它现在包含一个“暂存器”（Scratchpad）来记录其内部的思考过程。
    """

    def __init__(self, api_key: str, tools: Optional[List[ToolInterface]] = None, system_prompt: Optional[str] = None, short_term_memory_max_messages: int = 6):
        """
        初始化基础Agent。

        Args:
            api_key (str): 用于初始化ChatSession的Google API密钥。
            tools (Optional[List[ToolInterface]]): 一个可选的工具列表，供Agent使用。
            system_prompt (Optional[str]): 一个可选的系统提示，用于指导Agent的行为。
            short_term_memory_max_messages (int): 短期记忆中保留的最大消息数量。
        """
        self.session = ChatSession(api_key=api_key, system_prompt=system_prompt)
        self.tools = tools if tools is not None else []
        self.tool_map = {tool.name: tool for tool in self.tools}
        self.scratchpad: List[str] = []
        self.short_term_memory_max_messages = short_term_memory_max_messages

    def _clear_scratchpad(self):
        """清空暂存器。"""
        self.scratchpad = []

    def _add_to_scratchpad(self, entry: str):
        """向暂存器添加一条记录，并打印到控制台以供观察。"""
        print(f"[Scratchpad] {entry}")
        self.scratchpad.append(entry)

    def _get_formatted_short_term_memory(self) -> str:
        """获取并格式化短期记忆（最近的对话历史）。"""
        history = self.session.get_history()
        # 我们只关心最近的几条消息，并且排除系统消息
        recent_history = [msg for msg in history if msg['type'] != 'system'][-self.short_term_memory_max_messages:]
        
        if not recent_history:
            return ""

        formatted_history = "\n".join([f"{msg['type'].capitalize()}: {msg['content']}" for msg in recent_history])
        return f"--- 最近的对话历史 (短期记忆) ---\n{formatted_history}\n------------------------------------\n"

    def get_scratchpad(self) -> List[str]:
        """获取当前的暂存器内容。"""
        return self.scratchpad


    def run(self, user_input: str) -> str:
        """
        基础的run方法实现，现在会使用暂存器来记录思考过程，
        并且能够感知到ChatSession的上下文压缩事件。

        Args:
            user_input: 用户的输入。

        Returns:
            聊天会话返回的直接回复。
        """
        self._clear_scratchpad()
        self._add_to_scratchpad(f"Thought: 用户的新输入是 '{user_input}'。")
        self._add_to_scratchpad("Thought: 作为一个基础Agent，我的任务是直接将这个输入传递给大语言模型进行处理。")
        
        # 调用更新后的send_message，它会返回响应和是否压缩的标志
        response, was_compressed = self.session.send_message(user_input)
        
        if was_compressed:
            self._add_to_scratchpad("Observation: 对话历史已达到阈值，并被自动压缩为摘要。")

        self._add_to_scratchpad(f"Observation: 大语言模型返回了回复。")
        self._add_to_scratchpad(f"Final Answer: {response}")
        
        return response

    def __str__(self) -> str:
        """
        返回Agent的字符串表示形式。
        """
        tool_names = [tool.name for tool in self.tools]
        return f"BaseAgent(tools={tool_names})"
