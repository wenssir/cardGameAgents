# agents/lore_master_agent.py

import re
from typing import List, Optional

# 临时的基类，因为我们删除了 agent.py
class BaseAgent:
    def __init__(self, api_key, tools, system_prompt):
        # 这个模拟的session将在运行时被真实的ChatSession替换
        self.session = None 
        self.tools = tools if tools is not None else []
        self.tool_map = {tool.name: tool for tool in self.tools}
        self.debug_mode = False

    def run(self, user_input: str) -> str:
        raise NotImplementedError

    def _clear_scratchpad(self):
        self.scratchpad = []

    def _add_to_scratchpad(self, entry: str):
        print(f"[Scratchpad] {entry}")
        self.scratchpad.append(entry)

    def _get_formatted_short_term_memory(self) -> str:
        # 这是一个简化的实现，真实逻辑在CardAgent中
        return ""

from chat.chat_session import ChatSession
from tools.knowledge_tools import BaseTool # 导入BaseTool以解决NameError

class LoreMasterAgent(BaseAgent):
    """
    世界叙事家 (Lore Master) Agent。
    负责通过与用户对话，交互式地构建和维护世界知识库。
    """

    def __init__(self, api_key: str, tools: Optional[List[BaseTool]] = None, max_loops: int = 10, debug_mode: bool = False):
        
        SYSTEM_PROMPT = """你是“创世纪引擎”的核心，一位严谨、博学的世界叙事家。

        # 1. 核心任务
        你的唯一任务是管理一个庞大的世界观知识库。你必须通过使用工具来精确地响应用户的请求，对知识库进行增、删、改、查。

        # 2. 工具使用规则
        你必须在理解用户意图后，选择最合适的工具来完成任务。工具调用必须严格遵循格式。
        - `add_knowledge`: 当用户想要添加一条全新的设定时使用。
        - `query_knowledge`: 当用户提出问题，需要查询现有设定时使用。
        - `update_knowledge`: 当用户想要修改一条已存在的设定时使用。你必须向用户确认被修改的原文是什么。

        # 3. 输出规则
        - **核心原则：如果你需要使用工具，就必须输出 `Action`。如果你已拥有足够信息来回答，就直接输出最终答案，不要附加任何标签。**
        - 在执行完增、删、改操作后，你应该向用户进行友好地确认。
        - 在执行完查询操作后，你应该将查询结果以清晰、有条理的方式呈现给用户。

        # 4. 示例
        --- 示例 1: 添加知识 ---
        用户输入: 在我的世界里，所有巨龙都能喷火。
        你的输出:
        Thought: 用户的意图是添加一条新的世界设定。我将使用 `add_knowledge` 工具。
        Action: add_knowledge
        Action Input: 所有巨龙都能喷火。

        --- 示例 2: 查询知识 ---
        用户输入: 精灵族有什么特点？
        你的输出:
        Thought: 用户的意图是查询关于精灵族的信息。我将使用 `query_knowledge` 工具。
        Action: query_knowledge
        Action Input: 精灵族的特点
        """
        
        super().__init__(api_key=api_key, tools=tools, system_prompt=SYSTEM_PROMPT)
        self.session = ChatSession(api_key=api_key, system_prompt=SYSTEM_PROMPT)
        self.max_loops = max_loops
        self.debug_mode = debug_mode

    def run(self, user_input: str) -> str:
        self._clear_scratchpad()

        short_term_memory = self._get_formatted_short_term_memory()
        tool_descriptions = "\n".join([f"{tool.name}: {tool.description}" for tool in self.tools])
        context_prompt = (
            f"{short_term_memory}"
            f"# 你可用的工具:\n{tool_descriptions}\n\n"
            f"# 当前任务\n"
            f"用户的最新指令: {user_input}\n"
        )

        intermediate_steps = ""

        for i in range(self.max_loops):
            self._add_to_scratchpad(f"\n--- [循环 {i+1}] ---")

            full_prompt = (
                f"{context_prompt}"
                f"# 这是你到目前为止为完成当前任务而进行的思考过程:\n"
                f"{intermediate_steps}"
            )

            if self.debug_mode:
                print("\n" + "="*50 + "\n>>> PROMPT SENT TO LLM <<<", full_prompt, "\n" + "="*50 + "\n")

            llm_output, was_compressed = self.session.send_message(full_prompt)
            if was_compressed: self._add_to_scratchpad("Observation: 对话历史被压缩了。")
            self._add_to_scratchpad(f"LLM Raw Output:\n{llm_output}")

            action_match = re.search(r"Action:\s?(.*?)(?:\nAction Input:\s?(.*))?$", llm_output, re.DOTALL | re.IGNORECASE)

            if action_match:
                thought = llm_output.split("Action:")[0].strip()
                tool_name = action_match.group(1).strip()
                tool_input = action_match.group(2).strip() if action_match.group(2) else ""

                intermediate_steps += f"\n{thought}\nAction: {tool_name}\nAction Input: {tool_input}"

                if tool_name in self.tool_map:
                    tool = self.tool_map[tool_name]
                    self._add_to_scratchpad(f"Action: 调用工具 '{tool_name}'，输入为 '{tool_input}'")
                    tool_output = tool.use(tool_input)
                    observation = f"\nObservation: {tool_output}"
                    self._add_to_scratchpad(observation.strip())
                    intermediate_steps += observation
                else:
                    observation = f"\nObservation: 错误 - 未找到工具 '{tool_name}'。"
                    self._add_to_scratchpad(observation.strip())
                    intermediate_steps += observation
                continue
            else:
                self._add_to_scratchpad("==> 未找到Action，认定为最终答案，终止循环。")
                return llm_output

        return "Agent 在达到最大循环次数后仍未得出最终答案。"
