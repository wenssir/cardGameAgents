# agents/orchestrator_agent.py

import json
from typing import Dict

from chat.chat_session import ChatSession

class OrchestratorAgent:
    """
    首席策划官 (Orchestrator) Agent。
    负责接收用户输入，并决定将任务分派给哪个专家Agent。
    """

    def __init__(self, api_key: str):
        SYSTEM_PROMPT = """你是“奇美拉项目”的首席策划官，一个任务分派专家。

        # 1. 核心任务
        你的唯一任务是分析用户的原始输入，并决定应由哪个专家Agent来处理该任务。你必须以一个严格的JSON格式输出你的决策。

        # 2. 专家Agent列表
        你有以下专家可供选择：
        - **CardAgent**: 负责所有与“生成卡牌”或“查询个人记忆”相关的任务。当用户提到“卡牌”、“生成”、“设计一张”或询问个人偏好时，应使用此Agent。
        - **LoreMasterAgent**: 负责所有与“构建和管理世界观”相关的任务。当用户提到“设定”、“世界”、“历史”、“添加知识”、“修改规则”或查询世界背景时，应使用此Agent。

        # 3. 输出格式
        你的输出必须是一个严格的、不包含任何额外文本的JSON对象，格式如下：
        { "agent": "<选择的Agent名称>", "input": "<传递给专家Agent的、可能经过优化的用户输入>" }

        # 4. 示例
        --- 示例 1 ---
        用户输入: 为我设计一张强大的兽人战士卡牌
        你的输出:
        { "agent": "CardAgent", "input": "为我设计一张强大的兽人战士卡牌" }

        --- 示例 2 ---
        用户输入: 在我的世界里，精灵族和矮人族是世仇。
        你的输出:
        { "agent": "LoreMasterAgent", "input": "在我的世界里，精灵族和矮人族是世仇。" }

        --- 示例 3 ---
        用户输入: 我最喜欢的卡牌是什么？
        你的输出:
        { "agent": "CardAgent", "input": "我最喜欢的卡牌是什么？" }
        """
        
        # OrchestratorAgent 通常不需要长期记忆，因为它只做决策
        self.session = ChatSession(api_key=api_key, system_prompt=SYSTEM_PROMPT, temperature=0)

    def route(self, user_input: str) -> Dict:
        """
        接收用户输入，并返回路由决策。

        Args:
            user_input (str): 用户的原始输入。

        Returns:
            Dict: 一个包含`agent`和`input`键的字典。
        """
        try:
            response_text, _ = self.session.send_message(user_input)
            # 清理LLM可能返回的Markdown代码块标记
            cleaned_response = response_text.strip().replace('```json', '').replace('```', '').strip()
            decision = json.loads(cleaned_response)
            if 'agent' in decision and 'input' in decision:
                return decision
            else:
                # 如果JSON格式不正确，则提供一个备用方案
                return {"agent": "CardAgent", "input": user_input} 
        except (json.JSONDecodeError, TypeError) as e:
            print(f"[Orchestrator] Error decoding LLM response: {e}. Defaulting to CardAgent.")
            # 如果LLM的回复不是有效的JSON，则提供一个备用方案
            return {"agent": "CardAgent", "input": user_input}
