# main.py

import os
import sys
import json
import readline
from dotenv import load_dotenv
from pydantic import ValidationError

# 将项目根目录添加到Python路径中
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from .graph import app
from schemas import CardManifest
from langchain_core.messages import HumanMessage, AIMessage
from .callbacks import TokenUsageCallbackHandler

def print_manifest(manifest: CardManifest):
    """格式化并打印卡牌清单。"""
    print("\n[卡牌规划清单]:")
    print("-" * 30)
    print(f"章节: {manifest.chapter_name}")
    print(f"预估时长: {manifest.estimated_playtime_minutes}分钟")
    print(f"卡牌总数: {manifest.total_cards}张")
    print("\n--- 分布 ---")
    print(f"稀有度: {manifest.rarity_distribution}")
    print(f"角  色: {manifest.role_distribution}")
    print(f"类  型: {manifest.type_distribution}")
    print("\n--- 设计建议 ---")
    for suggestion in manifest.suggestions:
        print(f"- {suggestion}")
    print("-" * 30)

def main():
    """
    项目的主入口函数。
    """
    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key or api_key == "YOUR_API_KEY_HERE":
        print("错误：GOOGLE_API_KEY 环境变量未设置或无效。")
        return

    print("--- 欢迎来到 Project Chimera --- ")
    print("系统已就绪。请输入您的任何请求。")

    session_total_tokens = 0
    messages_history = []

    while True:
        try:
            user_input = input("\n您 > ")
            if user_input.lower() in ["退出", "exit", "quit"]:
                print("感谢使用，再见！")
                break
            if not user_input.strip():
                continue

            token_callback = TokenUsageCallbackHandler()
            config = {"callbacks": [token_callback]}

            print("--- 系统正在处理您的请求... ---")
            
            # 强化自动模式检测
            auto_mode_keywords = ["自动", "全自动", "一键", "生成套牌", "构建", "设计章节"]
            auto_mode = any(keyword in user_input for keyword in auto_mode_keywords)
            
            if auto_mode:
                print("\n=============================")
                print("---  自动模式已激活  ---")
                print("=============================\n")

            initial_state = {
                "messages": messages_history,
                "user_input": user_input,
                "intermediate_results": [],
                "auto_mode": auto_mode
            }

            messages_history.append(HumanMessage(content=user_input))

            final_state = app.invoke(initial_state, config=config)

            turn_tokens = token_callback.total_tokens
            session_total_tokens += turn_tokens
            print(f"\n本次交互总消耗: {turn_tokens} tokens")
            
            result = final_state.get("agent_outcome", "任务完成，但没有输出。")
            
            try:
                # 尝试将最终结果解析为JSON数组（套牌）或单个JSON对象（规划清单）
                parsed_json = json.loads(result.strip().replace("```json", "").replace("```", ""))
                if isinstance(parsed_json, list):
                    print(f"\n[AI的最终回应 - 生成套牌 ({len(parsed_json)}张卡牌)]:")
                    print(json.dumps(parsed_json, indent=2, ensure_ascii=False))
                elif isinstance(parsed_json, dict) and "chapter_name" in parsed_json:
                    manifest = CardManifest(**parsed_json)
                    print_manifest(manifest)
                else:
                    raise ValueError("Not a recognized JSON structure")
            except (json.JSONDecodeError, TypeError, SyntaxError, ValueError, ValidationError):
                print(f"\n[AI的最终回应]:")
                print("-" * 30)
                print(result)
                print("-" * 30)

            messages_history.append(AIMessage(content=str(result)))

        except KeyboardInterrupt:
            print("\n程序被用户中断。再见！")
            break
        except Exception as e:
            print(f"\n发生了一个意料之外的错误: {e}")
            import traceback
            traceback.print_exc()

    print("\n" + "="*40)
    print(f"本次会话总共消耗: {session_total_tokens} tokens")
    print("="*40)


if __name__ == "__main__":
    main()
