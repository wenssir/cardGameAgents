# debug_card_agent.py

import os
import json
from dotenv import load_dotenv

# 将项目根目录添加到Python路径中
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.factory import create_card_agent

# --- 1. 定义输入 ---

# 【世界观圣经 (WORLD_BIBLE)】
WORLD_BIBLE_CONTENT = """### **《猫之流浪：街角传说》卡牌设定**

**核心主题：** 团结、生存、希望与城市边缘的温情。

**世界观背景：**

在人类光鲜亮丽的城市之下，存在着一个不为人知的、由流浪猫们构筑的隐秘社会。它们是城市的幽灵，穿梭于小巷、废墟与屋顶之间，在钢筋水泥的丛林中寻找生存的缝隙。这个世界充满危险——恶劣的天气、饥饿、疾病、凶猛的野狗，以及那些不友善的人类。但同时，这里也充满了希望——偶尔投喂的善意、温暖的纸箱、同伴的互助，以及对一个真正属于猫咪的“乐园”的憧憬。

猫咪们并非各自为战，它们以“猫群”的形式聚居，每个猫群都由一只经验丰富、智慧超群的“领袖猫”带领。它们有自己的规矩、自己的领地，甚至自己的“传说”——关于那些成功找到人类家庭的“家猫”，以及那些带领猫群度过危机的“英雄猫”。

**核心设定：**

1.  **猫群（Factions）：**
    *   **【垃圾桶帮】（Trashcan Scavengers）：** 居住在市场、餐馆后巷，擅长从人类垃圾中寻找食物。它们灵活、嗅觉敏锐，但体型通常偏瘦。
    *   **【屋顶守望者】（Rooftop Sentinels）：** 盘踞在城市高处，拥有广阔视野，擅长侦查和规避危险。它们通常体态矫健，反应迅速。
    *   **【公园守护者】（Park Guardians）：** 生活在城市公园或绿地，与自然更亲近，擅长利用地形和植物隐藏，也更懂得如何与小动物（比如鸟类、老鼠）周旋。
    *   **【废墟探险家】（Ruin Explorers）：** 栖息在废弃建筑、工地或旧工厂区，它们勇敢、好奇，擅长在复杂环境中寻找庇护所和稀有资源。

2.  **资源（Resources）：**
    *   **【饱食度】（Satiation）：** 代表猫咪的体力与健康。
    *   **【温暖度】（Warmth）：：** 代表猫咪在恶劣天气下的抵抗力。
    *   **【信任值】（Trust）：** 代表猫咪与人类或同伴的关系。
    *   **【情报】（Intel）：** 关于食物、危险或新地点的线索。

3.  **卡牌类型：**
    *   **【猫咪卡】（Cat Cards）：**
    *   **【行动卡】（Action Cards）：**
    *   **【事件卡】（Event Cards）：**
    *   **【装备/道具卡】（Item Cards）：**

**美术风格：**

以写实与半写实结合，强调猫咪的眼神和姿态，既有流浪猫的坚韧与野性，又不失猫科动物的优雅与可爱。
"""

# 【生成蓝图 (GENERATION_BLUEPRINT)】
GENERATION_BLUEPRINT_JSON = """{  "chapter_name": "街角传说：生存序章",  "estimated_playtime_minutes": 45,  "total_cards": 75,  "rarity_distribution": {    "Common": 45,    "Rare": 19,    "Legendary": 11  },  "role_distribution": {    "Fighter": 8,    "Scout": 8,    "Support": 7,    "Diplomat": 7,    "General Utility": 45  },  "type_distribution": {    "Cat Card": 30,    "Action Card": 25,    "Event Card": 10,    "Item Card": 10  },  "suggestions": [    "确保卡牌效果与饱食度、温暖度、信任值、情报等核心资源紧密结合，以强化生存主题。",    "本章节应着重引入至少两个主要猫群（例如：垃圾桶帮和屋顶守望者）的特色卡牌，让玩家体验不同的生存策略。"  ]} """

# 【具体指令 (SPECIFIC_INSTRUCTION)】
# 你可以修改这个指令来测试不同的生成任务
SPECIFIC_INSTRUCTION = "请根据一个'街角传说：生存序章'主题，生成3张'Fighter'角色的'Cat Card'卡牌。"

def main():
    """独立调用CardAgent进行调试。"""
    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key or api_key == "YOUR_API_KEY_HERE":
        print("错误：GOOGLE_API_KEY 环境变量未设置或无效。")
        return

    print("--- [Debug] 正在创建CardAgent... ---")
    card_agent = create_card_agent(auto_mode=True, debug_mode=True)
    executor = card_agent.as_executor()

    print(f"--- [Debug] 正在下达指令: {SPECIFIC_INSTRUCTION} ---")
    
    # 2. 准备输入，填充模板
    result = executor.invoke({
        "world_bible_content": WORLD_BIBLE_CONTENT,
        "generation_blueprint_json": GENERATION_BLUEPRINT_JSON,
        "specific_instruction": SPECIFIC_INSTRUCTION
    })

    output = result.get("output", "执行失败，没有输出。")

    print("\n" + "="*50)
    print("         >>> RAW AGENT OUTPUT <<<         ")
    print("="*50 + "\n")
    print(output)
    print("\n" + "="*50)

    # 3. 尝试解析并美化输出
    print("\n" + "="*50)
    print("       >>> PARSED & PRETTIFIED <<<        ")
    print("="*50 + "\n")
    try:
        parsed_json = json.loads(output.strip().replace("```json", "").replace("```", ""))
        print(json.dumps(parsed_json, indent=2, ensure_ascii=False))
    except json.JSONDecodeError as e:
        print(f"无法将输出解析为JSON。错误: {e}")
        print("原始输出如上所示。")
    print("\n" + "="*50)

if __name__ == "__main__":
    main()