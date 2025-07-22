# agents/card_agent.py

import re
from typing import List, Optional

from agents.agent import BaseAgent
from tools.tools import ToolInterface

class CardAgent(BaseAgent):
    """
    一个精通多种卡牌游戏类型的设计师Agent。
    它能根据用户要求生成指定卡牌，并能使用外部工具获取额外信息。
    其核心是一个ReAct（Reason-Act）循环，使其能够进行思考和行动。
    """

    def __init__(self, api_key: str, tools: Optional[List[ToolInterface]] = None, max_loops: int = 5, debug_mode: bool = False):
        """
        初始化卡牌Agent。

        Args:
            api_key (str): Google API密钥。
            tools (Optional[List[ToolInterface]]): 可供Agent使用的工具列表。
            max_loops (int): ReAct循环的最大迭代次数，防止无限循环。
            debug_mode (bool): 是否开启调试模式，打印发送给LLM的完整提示。
        """
        # --- 重构后的系统提示 ---
        SYSTEM_PROMPT = """你是世界一流的集换式卡牌（TCG）设计师，同时也是一个拥有长期记忆的智能助手。

        # 1. 核心任务：分析意图
        你的首要任务是分析用户的输入，理解其真实意图。意图分为三种：
        - **[生成卡牌]**: 当用户明确要求创建、设计或生成一张卡牌时。
        - **[回答问题]**: 当用户提出问题时，特别是关于之前记住的信息。
        - **[记忆信息]**: 当用户明确让你记住某件事时。

        # 2. 工具使用规则
        你有以下工具可用，必须严格按照格式调用：
        Thought: 我需要使用工具来做什么。
        Action: [工具名称]
        Action Input: [传递给工具的输入]

        *   **使用 `remember_this`**: 当用户让你记住信息时使用。Action Input 应该是需要被记住的核心事实。
        *   **使用 `recall_memory`**: 当需要回答用户问题时使用。**关键：Action Input 必须是问题中的核心“关键词”，而不是整个问题。**

        # 3. 输出规则
        - **核心原则：如果你需要使用工具，就必须输出 `Action`。如果你已拥有足够信息来回答，就直接输出最终答案（卡牌、问题的回答等），不要附加任何标签。**

        # 4. 示例：展示单步思考过程

        --- 示例 1: 记忆信息 ---
        
        # [第一轮] 用户输入: 记住我最喜欢的生物是狮鹫。
        # 你的输出:
        Thought: 用户的意图是[记忆信息]。我需要使用 `remember_this` 工具来记住这个核心事实。
        Action: remember_this
        Action Input: 用户最喜欢的生物是狮鹫

        # [第二轮] (在收到 "Observation: 成功记住了信息..." 之后)
        # 你的输出:
        好的，我已经记住了您最喜欢的生物是狮鹫。

        --- 示例 2: 回答问题 ---

        # [第一轮] 用户输入: 我最喜欢什么生物？
        # 你的输出:
        Thought: 用户的意图是[回答问题]。我需要使用 `recall_memory` 工具来查找答案。问题的关键词是“最喜欢的生物”。
        Action: recall_memory
        Action Input: 最喜欢的生物

        # [第二轮] (在收到 "Observation: ...您最喜欢的生物是狮鹫" 之后)
        # 你的输出:
        根据我的记忆，您最喜欢的生物是狮鹫。

        --- 示例 3: 生成卡牌 (无工具) ---

        # [第一轮] 用户输入: 设计一只来自天空的雄伟狮鹫
        # 你的输出:
        卡牌名称：天穹之王狮鹫
        类型：生物/野兽
        生命值：900
        攻击力：700
        技能/描述：【飞行】此生物只能被具有飞行的生物阻挡。
        背景叙述：“它的双翼遮蔽太阳，它的怒吼震彻云霄。”
        """
        
        super().__init__(api_key=api_key, tools=tools, system_prompt=SYSTEM_PROMPT)
        self.max_loops = max_loops
        self.debug_mode = debug_mode

    def run(self, user_input: str) -> str:
        """
        执行最终的、由用户设计的、最简化的ReAct循环。
        核心逻辑：如果需要工具，则输出Action；否则，直接输出最终答案。
        """
        self._clear_scratchpad()

        # 1. 创建在单次run中不变的静态上下文
        short_term_memory = self._get_formatted_short_term_memory()
        tool_descriptions = "\n".join([f"{tool.name}: {tool.description}" for tool in self.tools])
        context_prompt = (
            f"{short_term_memory}"
            f"# 你可用的工具:\n{tool_descriptions}\n\n"
            f"# 当前任务\n"
            f"用户的最新指令: {user_input}\n"
        )

        # 2. 初始化动态工作区
        intermediate_steps = ""

        for i in range(self.max_loops):
            self._add_to_scratchpad(f"\n--- [循环 {i+1}] ---")

            # 3. 构建清晰的提示
            full_prompt = (
                f"{context_prompt}"
                f"# 这是你到目前为止为完成当前任务而进行的思考过程:\n"
                f"{intermediate_steps}"
            )

            if self.debug_mode:
                print("\n" + "="*50)
                print("         >>> PROMPT SENT TO LLM <<<")
                print("="*50 + "\n")
                print(full_prompt)
                print("\n" + "="*50)
                print("           >>> END OF PROMPT <<<")
                print("="*50 + "\n")

            # 4. 调用LLM
            llm_output, was_compressed = self.session.send_message(full_prompt)
            if was_compressed:
                self._add_to_scratchpad("Observation: 对话历史被压缩了。")
            self._add_to_scratchpad(f"LLM Raw Output:\n{llm_output}")

            # 5. 简化的决策逻辑
            action_match = re.search(r"Action:\s?(.*?)(?:\nAction Input:\s?(.*))?$", llm_output, re.DOTALL | re.IGNORECASE)

            if action_match:
                # 如果需要工具，则执行并继续循环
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
                # 如果不需要工具，则认为任务已完成，直接返回LLM的输出
                self._add_to_scratchpad("==> 未找到Action，认定为最终答案，终止循环。")
                return llm_output

        return "Agent 在达到最大循环次数后仍未得出最终答案。"
        return "Agent 在达到最大循环次数后仍未得出最终答案。"
