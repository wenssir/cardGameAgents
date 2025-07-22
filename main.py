# main.py

import os
import sys
import readline
from dotenv import load_dotenv

# 将项目根目录添加到Python路径中
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.orchestrator_agent import OrchestratorAgent
from agents import AGENT_REGISTRY

def main():
    """
    项目的主入口函数，现在是一个由Orchestrator驱动的多Agent系统。
    """
    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key or api_key == "YOUR_API_KEY_HERE":
        print("错误：GOOGLE_API_KEY 环境变量未设置或无效。")
        return

    print("--- 欢迎来到 Project Chimera --- ")
    print("正在初始化首席策划官 (Orchestrator)...")
    orchestrator = OrchestratorAgent(api_key=api_key)
    print("系统已就绪。请输入您的任何请求。")

    # 缓存已实例化的Agent，避免重复创建
    agent_cache = {}

    while True:
        try:
            user_input = input("\n您 > ")
            if user_input.lower() in ["退出", "exit", "quit"]:
                print("感谢使用，再见！")
                break
            if not user_input.strip():
                continue

            # 1. 将用户输入发送给Orchestrator进行路由
            print("--- 首席策划官正在分析您的请求... ---")
            routing_decision = orchestrator.route(user_input)
            agent_name = routing_decision.get('agent')
            agent_input = routing_decision.get('input')
            print(f"--> 决策：将任务 '{agent_input}' 分派给 {agent_name}")

            # 2. 检查决策是否有效
            if agent_name not in AGENT_REGISTRY:
                print(f"错误：首席策划官返回了一个未知的Agent名称 '{agent_name}'。请重试。")
                continue

            # 3. 从缓存或注册表中获取并实例化专家Agent
            if agent_name in agent_cache:
                expert_agent = agent_cache[agent_name]
            else:
                print(f"--- 正在唤醒专家: {agent_name} ---")
                agent_info = AGENT_REGISTRY[agent_name]
                # 实例化所需的工具
                tools = [tool_class() for tool_class in agent_info['tools']]
                expert_agent = agent_info['class'](api_key=api_key, tools=tools)
                agent_cache[agent_name] = expert_agent

            # 4. 执行任务
            print(f"--- {agent_name} 开始执行任务 ---")
            final_answer = expert_agent.run(agent_input)
            print(f"--- {agent_name} 完成任务 ---")

            print(f"\n[AI的回应]:")
            print("-" * 30)
            print(final_answer)
            print("-" * 30)

        except KeyboardInterrupt:
            print("\n程序被用户中断。再见！")
            break
        except Exception as e:
            print(f"\n发生了一个意料之外的错误: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    main()
