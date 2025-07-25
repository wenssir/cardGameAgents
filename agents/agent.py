# agents/agent.py

from abc import ABC, abstractmethod
from typing import List, Optional
from langchain.agents import AgentExecutor
from langchain_core.tools import BaseTool

class BaseAgent(ABC):
    """所有专家Agent的统一抽象基类。"""

    def __init__(self, tools: Optional[List[BaseTool]] = None, debug_mode: bool = False, auto_mode: bool = False):
        """
        初始化一个基础Agent。

        Args:
            tools (Optional[List[BaseTool]]): Agent可以使用的工具列表。
            debug_mode (bool): 是否开启调试模式。
            auto_mode (bool): Agent是否处于自动模式。
        """
        self.tools = tools if tools is not None else []
        self.debug_mode = debug_mode
        self.auto_mode = auto_mode

    @abstractmethod
    def as_executor(self) -> AgentExecutor:
        """
        将Agent自身转换为一个可执行的AgentExecutor。
        所有子类都必须实现此方法，以定义如何将自身的配置（提示、工具等）
        打包成一个标准的LangChain可执行对象。
        """
        raise NotImplementedError("Agent的子类必须实现as_executor方法。")
