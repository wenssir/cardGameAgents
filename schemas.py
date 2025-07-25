# schemas.py

from pydantic import BaseModel, Field
from typing import List, Dict

class Plan(BaseModel):
    """定义了由首席规划师生成的有序行动计划。"""
    plan: List[str] = Field(description="一个包含按正确顺序排列的专家Agent名称的数组。")

class CardManifest(BaseModel):
    """定义了一个游戏章节所需的卡牌清单结构。"""
    chapter_name: str = Field(description="章节名称")
    estimated_playtime_minutes: int = Field(description="预估的游戏时长（分钟）")
    total_cards: int = Field(description="本章节建议的卡牌总数")
    rarity_distribution: Dict[str, int] = Field(description="稀有度分布，例如 {'普通': 10, '稀有': 5, '史诗': 1}")
    role_distribution: Dict[str, int] = Field(description="角色/功能分布，例如 {'主角牌': 2, '小怪': 8, 'BOSS': 1}")
    type_distribution: Dict[str, int] = Field(description="卡牌类型分布，例如 {'攻击牌': 5, '技能牌': 4, '宝物牌': 2}")
    suggestions: List[str] = Field(description="对具体卡牌设计的一些高层建议或灵感")
