# tools/tools.py

from abc import ABC, abstractmethod

class ToolInterface(ABC):
    """工具接口，定义所有工具必须实现的方法。"""

    @abstractmethod
    def use(self, input_data: str) -> str:
        """
        使用工具的核心方法。

        Args:
            input_data: 提供给工具的输入字符串。

        Returns:
            工具执行后返回的字符串结果。
        """
        pass

class BaseTool(ToolInterface):
    """
    一个基础工具类，提供了use方法的一个通用实现。
    所有具体的工具都可以继承自这个类，并根据需要重写use方法。
    """

    def __init__(self, name: str, description: str):
        """
        初始化基础工具。

        Args:
            name: 工具的名称，用于在Agent中识别和调用。
            description: 工具功能的详细描述，帮助Agent理解其用途。
        """
        self.name = name
        self.description = description

    def use(self, input_data: str) -> str:
        """
        基础的use方法实现。
        默认情况下，它只返回一个表示工具被调用的信息。
        具体的工具类应该重写此方法以实现其特定功能。

        Args:
            input_data: 提供给工具的输入字符串。

        Returns:
            一个表示工具已被调用的信息字符串。
        """
        return f"Tool '{self.name}' was called with input: {input_data}"

    def __str__(self) -> str:
        """
        返回工具的字符串表示形式，主要用于调试和日志记录。
        """
        return f"BaseTool(name='{self.name}', description='{self.description}')"
