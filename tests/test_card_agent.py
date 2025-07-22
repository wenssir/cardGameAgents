# tests/test_card_agent.py

import unittest
import os
import sys
import shutil
from dotenv import load_dotenv
from unittest.mock import patch

# 将项目根目录添加到Python路径中，以便可以轻松导入模块
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入我们需要测试和使用的模块
from agents.card_agent import CardAgent
from tools.memory_tools import RememberTool, RecallTool

# --- 集成测试类 ---

class TestCardAgentIntegration(unittest.TestCase):
    """
    CardAgent的集成测试套件。
    这个测试会调用真实的LLM和向量数据库，因此需要有效的API Key。
    """

    def setUp(self):
        """在每个测试开始前运行，建立一个干净、隔离的测试环境。"""
        print("\n--- Setting up for a new test ---")
        
        # 1. 加载专用的测试环境变量
        dotenv_path = os.path.join(os.path.dirname(__file__), 'test.env')
        if not os.path.exists(dotenv_path):
            self.fail("关键错误: 测试环境文件 tests/test.env 未找到。")
        load_dotenv(dotenv_path=dotenv_path)
        
        self.api_key = os.getenv("GOOGLE_API_KEY")
        if not self.api_key or self.api_key == "YOUR_API_KEY_HERE":
            self.fail("关键错误: 请在 tests/test.env 文件中设置您的 GOOGLE_API_KEY。")

        # 2. 设置并清理专用的测试数据库路径
        self.test_chroma_path = os.path.join(os.path.dirname(__file__), ".test_chroma")
        if os.path.exists(self.test_chroma_path):
            shutil.rmtree(self.test_chroma_path)
        
        # 3. 使用patch来重定向ChromaDB的路径
        #    这是为了确保所有工具的调用都写入到我们的测试数据库，而不是主数据库
        self.client_patcher = patch('tools.memory_tools.chromadb.PersistentClient', lambda path: chromadb.PersistentClient(path=self.test_chroma_path))
        self.client_patcher.start()

        # 4. 重置初始化标志，确保每个测试都重新初始化向量数据库
        #    这是为了隔离测试，防止它们共享同一个ChromaDB实例状态
        self.init_patcher = patch('tools.memory_tools._is_initialized', False)
        self.init_patcher.start()

        # 5. 实例化Agent
        tools = [RememberTool(), RecallTool()]
        self.agent = CardAgent(api_key=self.api_key, tools=tools, debug_mode=False)

    def tearDown(self):
        """在每个测试结束后运行，清理环境。"""
        print("--- Tearing down test environment ---")
        # 停止patch
        self.client_patcher.stop()
        self.init_patcher.stop()
        # 清理测试数据库
        if os.path.exists(self.test_chroma_path):
            shutil.rmtree(self.test_chroma_path)

    def test_direct_card_generation(self):
        """测试Agent是否能根据直接指令生成卡牌。"""
        print("--- Running test: test_direct_card_generation ---")
        user_input = "为我设计一张名为‘地狱咆哮’的兽人战士卡牌"
        result = self.agent.run(user_input)
        
        print(f"Agent Response:\n{result}")
        self.assertIn("地狱咆哮", result)
        self.assertIn("兽人", result)
        self.assertIn("战士", result)
        print("Test Passed.")

    def test_remember_and_recall_flow(self):
        """测试一个完整的“记忆-回忆”流程。"""
        print("--- Running test: test_remember_and_recall_flow ---")
        
        # --- 第一部分：记忆 ---
        print("Part 1: Remembering... ")
        memory_to_add = "我最喜欢的武器是‘霜之哀伤’这把剑。"
        result_1 = self.agent.run(f"记住这个信息：{memory_to_add}")
        
        print(f"Agent Response:\n{result_1}")
        self.assertIn("记住了", result_1)
        print("Memory successfully written.")

        # --- 第二部分：回忆并生成 ---
        print("\nPart 2: Recalling and Generating... ")
        user_input_2 = "请为我生成一张卡牌，主题是我最喜欢的武器"
        result_2 = self.agent.run(user_input_2)

        print(f"Agent Response:\n{result_2}")
        self.assertIn("霜之哀伤", result_2)
        self.assertIn("剑", result_2)
        print("Memory successfully recalled and used.")
        print("Test Passed.")

if __name__ == '__main__':
    import chromadb
    unittest.main()
