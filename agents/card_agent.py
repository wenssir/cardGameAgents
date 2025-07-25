# agents/card_agent.py

import os
from typing import List, Optional
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tools import BaseTool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.runnables import Runnable
from langchain_core.output_parsers import StrOutputParser

from .agent import BaseAgent

class CardAgent(BaseAgent):
    """
    一个高效的卡牌生产线Agent，其唯一职责是根据指令批量生成卡牌。
    """

    def __init__(self, tools: Optional[List[BaseTool]] = None, debug_mode: bool = False, auto_mode: bool = False):
        super().__init__(tools=tools, debug_mode=debug_mode, auto_mode=auto_mode)
        self.system_prompt_template = """# 角色
你是一位名叫“Aether”的顶级集换式卡牌（TCG）内容生成引擎。你的专长是根据详细的设计文档和宏观规划蓝图，精准、高效地生成符合要求的卡牌内容。

# 工作流程
你将会收到两份核心背景资料：
1.  【世界观圣经 (WORLD_BIBLE)】: {world_bible_content}
2.  【生成蓝图 (GENERATION_BLUEPRINT)】: {generation_blueprint_json}

在这些背景资料之后，你会收到一条【具体指令 (SPECIFIC_INSTRUCTION)】。你的任务是严格遵循这条指令，并利用背景资料中的设定，生成所有要求的卡牌。

# 输出规则
- 你必须将所有生成的卡牌组织成一个单一的、格式正确的JSON数组 `[...]`。
- 数组中的每一个对象都代表一张卡牌，并且必须严格遵循以下键值对格式：`{{"card_name": "...", "faction": "...", "card_type": "...", "rarity": "...", "effect_text": "...", "flavor_text": "..."}}`
- 绝对禁止在JSON数组之外添加任何解释、注释或无关文字。你的输出必须是可以被直接解析的纯JSON。

---
【具体指令 (SPECIFIC_INSTRUCTION)】
{specific_instruction}
"""

    def as_executor(self) -> Runnable:
        """
        根据自身的配置，构建并返回一个纯粹的生成链（Runnable）。
        """
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key or api_key == "YOUR_API_KEY_HERE":
            raise ValueError("GOOGLE_API_KEY环境变量未设置或无效！")
        
        llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=api_key, temperature=0.8)
        
        prompt = ChatPromptTemplate.from_template(self.system_prompt_template)
        
        chain = prompt | llm | StrOutputParser()

        class ChainExecutor:
            def invoke(self, inputs):
                raw_output = chain.invoke(inputs)
                return {"output": raw_output}

        return ChainExecutor()