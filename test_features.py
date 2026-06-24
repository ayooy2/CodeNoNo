"""
功能测试脚本
测试桌宠项目的核心功能模块：情绪系统、成长系统、成就系统、皮肤商店、完整交互流程
"""

import os
import sys
import json
import time
import shutil
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

# 确保能找到项目模块
sys.path.insert(0, str(Path(__file__).parent))

from PyQt5.QtWidgets import QApplication

# 创建全局 QApplication（PyQt5 要求）
_app = QApplication.instance()
if _app is None:
    _app = QApplication(sys.argv)

from emotion_system import EmotionState
from growth_system import GrowthSystem
from achievement_system import AchievementSystem, Achievement
from skin_shop import SkinShop


# ==================== 测试辅助工具 ====================

class TempDataManager:
    """临时数据目录管理，测试后自动清理"""

    def __init__(self, prefix="test_"):
        self.test_dir = Path(__file__).parent / "test_data_temp"
        self.prefix = prefix
        self._created_paths = []

    def get_path(self, name):
        """获取一个临时数据文件路径"""
        self.test_dir.mkdir(parents=True, exist_ok=True)
        path = self.test_dir / f"{self.prefix}{name}"
        self._created_paths.append(path)
        return path

    def cleanup(self):
        """清理所有临时文件"""
        for p in self._created_paths:
            if p.exists():
                p.unlink()
        if self.test_dir.exists():
            try:
                shutil.rmtree(self.test_dir)
            except Exception:
                pass


# ==================== 1. 情绪系统测试 ====================

class TestEmotionSystem(unittest.TestCase):
    """情绪系统测试"""

    def setUp(self):
        self.tmp = TempDataManager("emotion_")
        self.data_path = self.tmp.get_path("emotion.json")
        self.emotion = EmotionState(data_path=str(self.data_path))

    def tearDown(self):
        # 停止定时器，避免泄漏
        self.emotion.decay_timer.stop()
        self.tmp.cleanup()

    # ---------- 初始状态 ----------

    def test_initial_values(self):
        """测试情绪值初始化为默认值"""
        self.assertEqual(self.emotion.get_value("happiness"), 50)
        self.assertEqual(self.emotion.get_value("energy"), 100)
        self.assertEqual(self.emotion.get_value("hunger"), 50)
        self.assertEqual(self.emotion.get_value("affection"), 50)

    def test_initial_state_is_neutral(self):
        """测试初始状态为 neutral"""
        self.assertEqual(self.emotion.get_state(), "neutral")

    # ---------- apply_interaction 基本功能 ----------

    def test_apply_pet_interaction(self):
        """测试 apply_interaction('pet') 的效果"""
        old_happiness = self.emotion.get_value("happiness")
        old_affection = self.emotion.get_value("affection")
        old_energy = self.emotion.get_value("energy")

        result = self.emotion.apply_interaction("pet")
        self.assertTrue(result)
        self.assertEqual(self.emotion.get_value("happiness"), old_happiness + 10)
        self.assertEqual(self.emotion.get_value("affection"), old_affection + 5)
        self.assertEqual(self.emotion.get_value("energy"), old_energy - 2)

    def test_apply_feed_interaction(self):
        """测试 apply_interaction('feed') 的效果"""
        old_hunger = self.emotion.get_value("hunger")
        self.emotion.apply_interaction("feed")
        self.assertEqual(self.emotion.get_value("hunger"), old_hunger + 30)

    def test_apply_play_interaction(self):
        """测试 apply_interaction('play') 的效果"""
        old_happiness = self.emotion.get_value("happiness")
        old_energy = self.emotion.get_value("energy")
        self.emotion.apply_interaction("play")
        self.assertEqual(self.emotion.get_value("happiness"), old_happiness + 15)
        self.assertEqual(self.emotion.get_value("energy"), old_energy - 20)

    def test_apply_sleep_interaction(self):
        """测试 apply_interaction('sleep') 恢复精力"""
        self.emotion.set_value("energy", 10)
        self.emotion.apply_interaction("sleep")
        self.assertEqual(self.emotion.get_value("energy"), 60)  # 10 + 50

    def test_apply_ignore_interaction(self):
        """测试 apply_interaction('ignore') 降低情绪"""
        old_happiness = self.emotion.get_value("happiness")
        old_affection = self.emotion.get_value("affection")
        self.emotion.apply_interaction("ignore")
        self.assertEqual(self.emotion.get_value("happiness"), old_happiness - 5)
        self.assertEqual(self.emotion.get_value("affection"), old_affection - 3)

    def test_apply_unknown_interaction(self):
        """测试 apply_interaction 对未知类型返回 False"""
        result = self.emotion.apply_interaction("unknown_type")
        self.assertFalse(result)

    def test_apply_click_interaction(self):
        """测试 apply_interaction('click') 的效果"""
        old_happiness = self.emotion.get_value("happiness")
        self.emotion.apply_interaction("click")
        self.assertEqual(self.emotion.get_value("happiness"), old_happiness + 5)

    def test_apply_wave_interaction(self):
        """测试 apply_interaction('wave') 的效果"""
        old_happiness = self.emotion.get_value("happiness")
        old_affection = self.emotion.get_value("affection")
        self.emotion.apply_interaction("wave")
        self.assertEqual(self.emotion.get_value("happiness"), old_happiness + 8)
        self.assertEqual(self.emotion.get_value("affection"), old_affection + 5)

    # ---------- 边界检查 ----------

    def test_happiness_upper_bound(self):
        """测试 happiness 不超过 100"""
        self.emotion.set_value("happiness", 95)
        self.emotion.apply_interaction("pet")  # +10, 应该被截断到 100
        self.assertEqual(self.emotion.get_value("happiness"), 100)

    def test_happiness_lower_bound(self):
        """测试 happiness 不低于 0"""
        self.emotion.set_value("happiness", 3)
        self.emotion.apply_interaction("ignore")  # -5, 应该被截断到 0
        self.assertEqual(self.emotion.get_value("happiness"), 0)

    def test_energy_upper_bound(self):
        """测试 energy 不超过 100"""
        self.emotion.set_value("energy", 90)
        self.emotion.apply_interaction("sleep")  # +50, 应该被截断到 100
        self.assertEqual(self.emotion.get_value("energy"), 100)

    def test_energy_lower_bound(self):
        """测试 energy 不低于 0"""
        self.emotion.set_value("energy", 5)
        self.emotion.apply_interaction("play")  # -20, 应该被截断到 0
        self.assertEqual(self.emotion.get_value("energy"), 0)

    def test_hunger_lower_bound(self):
        """测试 hunger 不低于 0"""
        self.emotion.set_value("hunger", 5)
        self.emotion.apply_interaction("sleep")  # -10, 应该被截断到 0
        self.assertEqual(self.emotion.get_value("hunger"), 0)

    def test_set_value_clamps_to_max(self):
        """测试 set_value 将值限制在 max 范围内"""
        self.emotion.set_value("happiness", 200)
        self.assertEqual(self.emotion.get_value("happiness"), 100)

    def test_set_value_clamps_to_min(self):
        """测试 set_value 将值限制在 min 范围内"""
        self.emotion.set_value("happiness", -50)
        self.assertEqual(self.emotion.get_value("happiness"), 0)

    def test_set_value_unknown_dimension(self):
        """测试 set_value 对未知维度返回 False"""
        result = self.emotion.set_value("unknown_dim", 50)
        self.assertFalse(result)

    # ---------- 情绪状态转换 ----------

    def test_state_happy(self):
        """测试进入 happy 状态"""
        self.emotion.set_value("happiness", 80)
        self.emotion.set_value("energy", 60)
        self.assertEqual(self.emotion.get_state(), "happy")

    def test_state_sad(self):
        """测试进入 sad 状态"""
        self.emotion.set_value("happiness", 20)
        self.emotion.set_value("energy", 20)
        self.assertEqual(self.emotion.get_state(), "sad")

    def test_state_angry(self):
        """测试进入 angry 状态"""
        self.emotion.set_value("happiness", 20)
        self.emotion.set_value("energy", 70)
        self.assertEqual(self.emotion.get_state(), "angry")

    def test_state_tired(self):
        """测试进入 tired 状态"""
        self.emotion.set_value("energy", 15)
        self.assertEqual(self.emotion.get_state(), "tired")

    def test_state_hungry(self):
        """测试进入 hungry 状态"""
        self.emotion.set_value("hunger", 15)
        self.assertEqual(self.emotion.get_state(), "hungry")

    def test_state_loving(self):
        """测试进入 loving 状态"""
        self.emotion.set_value("affection", 90)
        self.assertEqual(self.emotion.get_state(), "loving")

    def test_state_transitions(self):
        """测试多次互动后的状态转换"""
        # 先重置为默认值
        self.emotion.reset()
        self.assertEqual(self.emotion.get_state(), "neutral")

        # 多次 pet 互动应该让情绪变 happy
        for _ in range(5):
            self.emotion.apply_interaction("pet")
        # happiness 应该已经很高
        self.assertGreaterEqual(self.emotion.get_value("happiness"), 70)

    def test_state_changed_signal(self):
        """测试状态变化信号是否发射"""
        callback = MagicMock()
        self.emotion.state_changed.connect(callback)
        # 将值设置为满足 happy 条件
        self.emotion.set_value("happiness", 80)
        self.emotion.set_value("energy", 60)
        callback.assert_called()

    # ---------- 其他方法 ----------

    def test_get_mood_score(self):
        """测试心情分数计算"""
        score = self.emotion.get_mood_score()
        self.assertGreaterEqual(score, 0)
        self.less_equal(score, 100)

    def test_get_mood_score_range(self):
        """测试心情分数在边界值时仍然有效"""
        # 所有值设为 0
        for dim in EmotionState.DIMENSIONS:
            self.emotion.set_value(dim, 0)
        score_min = self.emotion.get_mood_score()
        self.assertGreaterEqual(score_min, 0)

        # 所有值设为 100
        for dim in EmotionState.DIMENSIONS:
            self.emotion.set_value(dim, 100)
        score_max = self.emotion.get_mood_score()
        self.assertLessEqual(score_max, 100)

    def test_get_state_description(self):
        """测试状态描述"""
        self.emotion.set_value("happiness", 80)
        self.emotion.set_value("energy", 60)
        desc = self.emotion.get_state_description()
        self.assertEqual(desc, "开心")

    def test_reset(self):
        """测试 reset 恢复默认值"""
        self.emotion.set_value("happiness", 99)
        self.emotion.apply_interaction("feed")
        self.emotion.reset()
        self.assertEqual(self.emotion.get_value("happiness"), 50)
        self.assertEqual(self.emotion.get_value("energy"), 100)
        self.assertEqual(self.emotion.get_state(), "neutral")

    def test_save_and_load(self):
        """测试保存和加载情绪数据"""
        self.emotion.set_value("happiness", 85)
        self.emotion.apply_interaction("pet")
        self.emotion.save()

        # 创建新实例加载数据
        emotion2 = EmotionState(data_path=str(self.data_path))
        self.assertEqual(emotion2.get_value("happiness"), self.emotion.get_value("happiness"))
        emotion2.decay_timer.stop()

    def test_get_all_values(self):
        """测试 get_all_values 返回副本"""
        values = self.emotion.get_all_values()
        self.assertIn("happiness", values)
        self.assertIn("energy", values)
        self.assertIn("hunger", values)
        self.assertIn("affection", values)
        # 修改副本不应影响原始值
        values["happiness"] = 999
        self.assertNotEqual(self.emotion.get_value("happiness"), 999)

    def test_get_debug_info(self):
        """测试调试信息"""
        info = self.emotion.get_debug_info()
        self.assertIn("values", info)
        self.assertIn("state", info)
        self.assertIn("mood_score", info)

    # 便捷断言
    def less_equal(self, a, b):
        self.assertLessEqual(a, b)


# ==================== 2. 成长系统测试 ====================

class TestGrowthSystem(unittest.TestCase):
    """成长系统测试"""

    def setUp(self):
        self.tmp = TempDataManager("growth_")
        self.data_path = self.tmp.get_path("growth.json")
        self.growth = GrowthSystem(data_path=str(self.data_path))

    def tearDown(self):
        self.tmp.cleanup()

    # ---------- 初始状态 ----------

    def test_initial_level(self):
        """测试初始等级为 1"""
        self.assertEqual(self.growth.get_level(), 1)

    def test_initial_exp(self):
        """测试初始经验值为 0"""
        self.assertEqual(self.growth.get_exp(), 0)

    def test_initial_stage(self):
        """测试初始阶段为 baby"""
        self.assertEqual(self.growth.get_stage(), "baby")
        self.assertEqual(self.growth.get_stage_name(), "幼猫期")

    # ---------- add_exp 经验值增长 ----------

    def test_add_exp_basic(self):
        """测试 add_exp 基本增加经验值"""
        self.growth.add_exp(50, "test")
        self.assertEqual(self.growth.get_exp(), 50)
        self.assertEqual(self.growth.get_total_exp(), 50)

    def test_add_exp_accumulates(self):
        """测试经验值累加"""
        self.growth.add_exp(30, "test")
        self.growth.add_exp(20, "test")
        self.assertEqual(self.growth.get_exp(), 50)
        self.assertEqual(self.growth.get_total_exp(), 50)

    # ---------- add_interaction_exp 经验值增长 ----------

    def test_add_interaction_exp_click(self):
        """测试 click 互动获得经验值"""
        old_exp = self.growth.get_exp()
        self.growth.add_interaction_exp("click")
        self.assertEqual(self.growth.get_exp(), old_exp + 5)

    def test_add_interaction_exp_feed(self):
        """测试 feed 互动获得经验值"""
        old_exp = self.growth.get_exp()
        self.growth.add_interaction_exp("feed")
        self.assertEqual(self.growth.get_exp(), old_exp + 10)

    def test_add_interaction_exp_play(self):
        """测试 play 互动获得经验值"""
        old_exp = self.growth.get_exp()
        self.growth.add_interaction_exp("play")
        self.assertEqual(self.growth.get_exp(), old_exp + 15)

    def test_add_interaction_exp_talk(self):
        """测试 talk 互动获得经验值"""
        old_exp = self.growth.get_exp()
        self.growth.add_interaction_exp("talk")
        self.assertEqual(self.growth.get_exp(), old_exp + 20)

    def test_add_interaction_exp_unknown(self):
        """测试未知互动类型不增加经验值"""
        old_exp = self.growth.get_exp()
        self.growth.add_interaction_exp("unknown_type")
        self.assertEqual(self.growth.get_exp(), old_exp)

    # ---------- 等级提升逻辑 ----------

    def test_level_up_basic(self):
        """测试基本升级逻辑"""
        # 1级需要 1*100 + (1-1)*50 = 100 经验
        self.growth.add_exp(100, "test")
        self.assertEqual(self.growth.get_level(), 2)

    def test_level_up_multiple(self):
        """测试一次获得大量经验跳多级"""
        # 添加足够多的经验值来跳级
        self.growth.add_exp(1000, "test")
        self.assertGreater(self.growth.get_level(), 1)

    def test_exp_requirement_formula(self):
        """测试经验需求公式: level * 100 + (level - 1) * 50"""
        # 1级: 100, 2级: 250
        req_1 = self.growth._get_exp_requirement(1)
        self.assertEqual(req_1, 100)  # 1*100 + 0*50 = 100
        req_2 = self.growth._get_exp_requirement(2)
        self.assertEqual(req_2, 250)  # 2*100 + 1*50 = 250

    def test_level_up_signal(self):
        """测试升级时发射 level_up 信号"""
        callback = MagicMock()
        self.growth.level_up.connect(callback)
        self.growth.add_exp(100, "test")
        callback.assert_called()

    def test_exp_gained_signal(self):
        """测试获得经验时发射 exp_gained 信号"""
        callback = MagicMock()
        self.growth.exp_gained.connect(callback)
        self.growth.add_exp(50, "test")
        callback.assert_called_once_with(50, "test")

    def test_get_exp_to_next_level(self):
        """测试获取升级所需经验值"""
        needed = self.growth.get_exp_to_next_level()
        self.assertEqual(needed, 100)  # 1级需要 100 经验

    def test_get_exp_progress(self):
        """测试升级进度百分比"""
        self.growth.add_exp(50, "test")
        progress = self.growth.get_exp_progress()
        self.assertAlmostEqual(progress, 50.0, places=0)

    # ---------- 每日登录奖励 ----------

    def test_check_daily_login_first_time(self):
        """测试首次每日登录"""
        result = self.growth.check_daily_login()
        self.assertTrue(result)
        # 应该获得每日登录经验 (30)
        self.assertGreaterEqual(self.growth.get_total_exp(), 30)

    def test_check_daily_login_same_day(self):
        """测试同一天重复登录不重复奖励"""
        self.growth.check_daily_login()
        exp_after_first = self.growth.get_total_exp()
        result = self.growth.check_daily_login()
        self.assertFalse(result)
        self.assertEqual(self.growth.get_total_exp(), exp_after_first)

    def test_daily_streak_tracking(self):
        """测试连续登录天数记录"""
        self.growth.check_daily_login()
        stats = self.growth.get_stats()
        self.assertEqual(stats["daily_streak"], 1)

    # ---------- 统计更新 ----------

    def test_stats_update_on_feed(self):
        """测试 feed 统计更新"""
        self.growth.add_interaction_exp("feed")
        stats = self.growth.get_stats()
        self.assertEqual(stats["total_feeds"], 1)

    def test_stats_update_on_play(self):
        """测试 play 统计更新"""
        self.growth.add_interaction_exp("play")
        stats = self.growth.get_stats()
        self.assertEqual(stats["total_plays"], 1)

    def test_stats_update_on_talk(self):
        """测试 talk 统计更新"""
        self.growth.add_interaction_exp("talk")
        stats = self.growth.get_stats()
        self.assertEqual(stats["total_talks"], 1)

    def test_total_interactions_count(self):
        """测试总互动次数统计"""
        self.growth.add_interaction_exp("click")
        self.growth.add_interaction_exp("feed")
        self.growth.add_interaction_exp("play")
        stats = self.growth.get_stats()
        self.assertEqual(stats["total_interactions"], 3)

    # ---------- 成就解锁 ----------

    def test_unlock_achievement(self):
        """测试解锁成就"""
        result = self.growth.unlock_achievement("test_achievement")
        self.assertTrue(result)
        self.assertIn("test_achievement", self.growth.get_achievements())

    def test_unlock_achievement_duplicate(self):
        """测试重复解锁成就返回 False"""
        self.growth.unlock_achievement("test_achievement")
        result = self.growth.unlock_achievement("test_achievement")
        self.assertFalse(result)

    def test_unlock_achievement_gives_exp(self):
        """测试解锁成就获得经验值"""
        old_total = self.growth.get_total_exp()
        self.growth.unlock_achievement("test_achievement")
        # 成就奖励 100 经验
        self.assertEqual(self.growth.get_total_exp(), old_total + 100)

    # ---------- 成长阶段 ----------

    def test_stage_child_at_level_6(self):
        """测试 6 级进入少猫期"""
        # 直接设置等级来测试阶段
        self.growth.level = 6
        self.assertEqual(self.growth.get_stage(), "child")
        self.assertEqual(self.growth.get_stage_name(), "少猫期")

    def test_stage_teen_at_level_16(self):
        """测试 16 级进入青年期"""
        self.growth.level = 16
        self.assertEqual(self.growth.get_stage(), "teen")

    def test_stage_adult_at_level_31(self):
        """测试 31 级进入成猫期"""
        self.growth.level = 31
        self.assertEqual(self.growth.get_stage(), "adult")

    def test_stage_senior_at_level_51(self):
        """测试 51 级进入超能猫"""
        self.growth.level = 51
        self.assertEqual(self.growth.get_stage(), "senior")

    # ---------- 保存和加载 ----------

    def test_save_and_load(self):
        """测试成长数据保存和加载"""
        self.growth.add_exp(75, "test")
        self.growth.save()

        growth2 = GrowthSystem(data_path=str(self.data_path))
        self.assertEqual(growth2.get_exp(), 75)
        self.assertEqual(growth2.get_total_exp(), 75)

    def test_reset(self):
        """测试重置成长数据"""
        self.growth.add_exp(200, "test")
        self.growth.reset()
        self.assertEqual(self.growth.get_level(), 1)
        self.assertEqual(self.growth.get_exp(), 0)
        self.assertEqual(self.growth.get_total_exp(), 0)

    def test_get_debug_info(self):
        """测试调试信息"""
        info = self.growth.get_debug_info()
        self.assertIn("level", info)
        self.assertIn("exp", info)
        self.assertIn("stage", info)
        self.assertIn("stats", info)


# ==================== 3. 成就系统测试 ====================

class TestAchievementSystem(unittest.TestCase):
    """成就系统测试"""

    def setUp(self):
        self.tmp = TempDataManager("achievement_")
        self.data_path = self.tmp.get_path("achievements.json")
        self.ach = AchievementSystem(data_path=str(self.data_path))

    def tearDown(self):
        self.tmp.cleanup()

    # ---------- 初始化 ----------

    def test_default_achievements_loaded(self):
        """测试默认成就已加载"""
        all_achievements = self.ach.get_all_achievements()
        self.assertIn("first_click", all_achievements)
        self.assertIn("click_master", all_achievements)
        self.assertIn("feed_lover", all_achievements)

    def test_initial_stats(self):
        """测试初始统计数据"""
        stats = self.ach.get_stats()
        self.assertEqual(stats["total_clicks"], 0)
        self.assertEqual(stats["total_feeds"], 0)
        self.assertEqual(stats["total_plays"], 0)

    def test_no_achievements_unlocked_initially(self):
        """测试初始没有解锁的成就"""
        unlocked = self.ach.get_unlocked_achievements()
        self.assertEqual(len(unlocked), 0)

    # ---------- increment_stat 统计更新 ----------

    def test_increment_stat_clicks(self):
        """测试 increment_stat 增加点击统计"""
        self.ach.increment_stat("total_clicks")
        self.ach.increment_stat("total_clicks")
        stats = self.ach.get_stats()
        self.assertEqual(stats["total_clicks"], 2)

    def test_increment_stat_feeds(self):
        """测试 increment_stat 增加喂食统计"""
        self.ach.increment_stat("total_feeds")
        stats = self.ach.get_stats()
        self.assertEqual(stats["total_feeds"], 1)

    def test_increment_stat_custom_amount(self):
        """测试 increment_stat 自定义增量"""
        self.ach.increment_stat("total_clicks", 10)
        stats = self.ach.get_stats()
        self.assertEqual(stats["total_clicks"], 10)

    def test_increment_stat_unknown_stat(self):
        """测试 increment_stat 对未知统计不报错"""
        self.ach.increment_stat("unknown_stat")  # 不应抛异常
        stats = self.ach.get_stats()
        self.assertNotIn("unknown_stat", stats)

    # ---------- 成就解锁条件 ----------

    def test_first_click_achievement_unlock(self):
        """测试 '初次见面' 成就解锁"""
        self.ach.increment_stat("total_clicks")
        unlocked = self.ach.get_unlocked_achievements()
        self.assertIn("first_click", unlocked)

    def test_click_master_achievement_unlock(self):
        """测试 '摸头大师' 成就需要100次点击"""
        # 99次不应解锁
        self.ach.increment_stat("total_clicks", 99)
        unlocked = self.ach.get_unlocked_achievements()
        self.assertNotIn("click_master", unlocked)

        # 第100次解锁
        self.ach.increment_stat("total_clicks")
        unlocked = self.ach.get_unlocked_achievements()
        self.assertIn("click_master", unlocked)

    def test_feed_lover_achievement_unlock(self):
        """测试 '美食家' 成就需要50次喂食"""
        self.ach.increment_stat("total_feeds", 50)
        unlocked = self.ach.get_unlocked_achievements()
        self.assertIn("feed_lover", unlocked)

    def test_play_partner_achievement_unlock(self):
        """测试 '玩耍伙伴' 成就需要30次玩耍"""
        self.ach.increment_stat("total_plays", 30)
        unlocked = self.ach.get_unlocked_achievements()
        self.assertIn("play_partner", unlocked)

    def test_chat_friend_achievement_unlock(self):
        """测试 '聊天好友' 成就需要20次对话"""
        self.ach.increment_stat("total_talks", 20)
        unlocked = self.ach.get_unlocked_achievements()
        self.assertIn("chat_friend", unlocked)

    def test_level_5_achievement(self):
        """测试 '初出茅庐' 成就需要等级5"""
        self.ach.update_stats(level=5)
        unlocked = self.ach.get_unlocked_achievements()
        self.assertIn("level_5", unlocked)

    def test_level_achievement_not_triggered_too_early(self):
        """测试等级不足时不解锁"""
        self.ach.update_stats(level=4)
        unlocked = self.ach.get_unlocked_achievements()
        self.assertNotIn("level_5", unlocked)

    def test_streak_7_achievement(self):
        """测试 '连续登录' 成就需要7天连续"""
        self.ach.increment_stat("daily_streak", 7)
        unlocked = self.ach.get_unlocked_achievements()
        self.assertIn("streak_7", unlocked)

    def test_achievement_unlock_signal(self):
        """测试成就解锁时发射信号"""
        callback = MagicMock()
        self.ach.achievement_unlocked.connect(callback)
        self.ach.increment_stat("total_clicks")
        callback.assert_called()

    def test_achievement_not_double_unlock(self):
        """测试成就不会重复解锁"""
        self.ach.increment_stat("total_clicks")
        achievement = self.ach.get_achievement("first_click")
        self.assertTrue(achievement.unlocked)

        # 再次触发不应再次 unlock
        self.ach.increment_stat("total_clicks")
        # 如果重复 unlock 会有问题，但这里主要验证状态一致
        self.assertTrue(achievement.unlocked)

    # ---------- check_time_achievements ----------

    def test_check_time_achievements_morning(self):
        """测试早上6点前互动触发早起成就"""
        with patch("achievement_system.datetime") as mock_dt:
            mock_now = MagicMock()
            mock_now.hour = 5
            mock_dt.now.return_value = mock_now

            self.ach.check_time_achievements()
            stats = self.ach.get_stats()
            self.assertEqual(stats["early_interactions"], 1)

    def test_check_time_achievements_late_night(self):
        """测试凌晨0-6点互动触发夜猫子成就"""
        with patch("achievement_system.datetime") as mock_dt:
            mock_now = MagicMock()
            mock_now.hour = 2
            mock_dt.now.return_value = mock_now

            self.ach.check_time_achievements()
            stats = self.ach.get_stats()
            # 凌晨2点既是 early 又是 late
            self.assertEqual(stats["early_interactions"], 1)
            self.assertEqual(stats["late_interactions"], 1)

    def test_check_time_achievements_normal_hours(self):
        """测试正常时间段不触发特殊成就"""
        with patch("achievement_system.datetime") as mock_dt:
            mock_now = MagicMock()
            mock_now.hour = 14  # 下午2点
            mock_dt.now.return_value = mock_now

            self.ach.check_time_achievements()
            stats = self.ach.get_stats()
            self.assertEqual(stats["early_interactions"], 0)
            self.assertEqual(stats["late_interactions"], 0)

    # ---------- 进度和分类 ----------

    def test_get_progress(self):
        """测试成就进度查询"""
        progress = self.ach.get_progress()
        self.assertEqual(progress["unlocked"], 0)
        self.assertGreater(progress["total"], 0)
        self.assertEqual(progress["percentage"], 0.0)

    def test_get_achievements_by_category(self):
        """测试按分类获取成就"""
        interaction_achievements = self.ach.get_achievements_by_category("interaction")
        self.assertIn("first_click", interaction_achievements)
        self.assertIn("feed_lover", interaction_achievements)

    def test_get_locked_achievements(self):
        """测试获取未解锁成就"""
        locked = self.ach.get_locked_achievements()
        self.assertIn("first_click", locked)
        # 解锁一个
        self.ach.increment_stat("total_clicks")
        locked = self.ach.get_locked_achievements()
        self.assertNotIn("first_click", locked)

    def test_overall_progress_percentage(self):
        """测试整体进度百分比"""
        self.ach.increment_stat("total_clicks")  # 解锁 first_click
        progress = self.ach.get_progress()
        self.assertGreater(progress["percentage"], 0)

    # ---------- 重置 ----------

    def test_reset_achievement(self):
        """测试重置单个成就"""
        self.ach.increment_stat("total_clicks")
        self.assertTrue(self.ach.get_achievement("first_click").unlocked)

        result = self.ach.reset_achievement("first_click")
        self.assertTrue(result)
        self.assertFalse(self.ach.get_achievement("first_click").unlocked)

    def test_reset_nonexistent_achievement(self):
        """测试重置不存在的成就返回 False"""
        result = self.ach.reset_achievement("nonexistent")
        self.assertFalse(result)

    def test_reset_all_achievements(self):
        """测试重置所有成就"""
        self.ach.increment_stat("total_clicks")
        self.ach.increment_stat("total_feeds", 50)
        self.ach.reset_all_achievements()
        unlocked = self.ach.get_unlocked_achievements()
        self.assertEqual(len(unlocked), 0)

    # ---------- save / load ----------

    def test_save_and_load(self):
        """测试成就数据保存和加载"""
        self.ach.increment_stat("total_clicks")
        # increment_stat 已经调用了 _check_achievements 和 _save_data

        ach2 = AchievementSystem(data_path=str(self.data_path))
        stats = ach2.get_stats()
        self.assertEqual(stats["total_clicks"], 1)
        # 检查成就是否解锁
        unlocked = ach2.get_unlocked_achievements()
        # first_click 需要 total_clicks >= 1，应该已解锁
        self.assertTrue(len(unlocked) > 0 or stats["total_clicks"] >= 1)

    def test_get_status(self):
        """测试获取系统状态"""
        status = self.ach.get_status()
        self.assertIn("total_achievements", status)
        self.assertIn("unlocked_achievements", status)
        self.assertIn("completion_percentage", status)


# ==================== 4. 皮肤商店测试 ====================

class TestSkinShop(unittest.TestCase):
    """皮肤商店测试"""

    def setUp(self):
        self.tmp = TempDataManager("skin_shop_")
        self.data_path = self.tmp.get_path("skin_shop.json")
        self.shop = SkinShop(data_path=str(self.data_path))

    def tearDown(self):
        self.tmp.cleanup()

    # ---------- 初始化 ----------

    def test_default_skins_loaded(self):
        """测试默认皮肤已加载"""
        all_skins = self.shop.get_all_skins()
        self.assertIn("default", all_skins)
        self.assertIn("cute", all_skins)
        self.assertIn("cool", all_skins)

    def test_default_skin_unlocked(self):
        """测试默认皮肤已解锁"""
        default_skin = self.shop.get_skin("default")
        self.assertFalse(default_skin.locked)

    def test_other_skins_locked(self):
        """测试其他皮肤默认锁定"""
        cute_skin = self.shop.get_skin("cute")
        self.assertTrue(cute_skin.locked)

    def test_initial_coins_zero(self):
        """测试初始金币为 0"""
        self.assertEqual(self.shop.get_coins(), 0)

    def test_initial_equipped_skin(self):
        """测试初始装备的皮肤为 default"""
        self.assertEqual(self.shop.get_equipped_skin(), "default")

    # ---------- add_coins 金币增加 ----------

    def test_add_coins(self):
        """测试添加金币"""
        self.shop.add_coins(100)
        self.assertEqual(self.shop.get_coins(), 100)

    def test_add_coins_accumulates(self):
        """测试金币累加"""
        self.shop.add_coins(50)
        self.shop.add_coins(30)
        self.assertEqual(self.shop.get_coins(), 80)

    def test_coins_changed_signal(self):
        """测试金币变化信号"""
        callback = MagicMock()
        self.shop.coins_changed.connect(callback)
        self.shop.add_coins(100)
        callback.assert_called_once_with(100)

    # ---------- purchase_skin 购买逻辑 ----------

    def test_purchase_skin_success(self):
        """测试成功购买皮肤"""
        self.shop.add_coins(200)
        result = self.shop.purchase_skin("cute")
        self.assertTrue(result)
        # 金币应该扣除
        self.assertEqual(self.shop.get_coins(), 100)  # 200 - 100
        # 皮肤应该解锁
        self.assertFalse(self.shop.get_skin("cute").locked)

    def test_purchase_skin_insufficient_coins(self):
        """测试金币不足时购买失败"""
        self.shop.add_coins(50)
        result = self.shop.purchase_skin("cute")  # 需要 100
        self.assertFalse(result)
        # 金币不应变化
        self.assertEqual(self.shop.get_coins(), 50)
        # 皮肤仍锁定
        self.assertTrue(self.shop.get_skin("cute").locked)

    def test_purchase_skin_already_owned(self):
        """测试购买已拥有的皮肤失败"""
        self.shop.add_coins(200)
        self.shop.purchase_skin("cute")
        result = self.shop.purchase_skin("cute")
        self.assertFalse(result)

    def test_purchase_skin_nonexistent(self):
        """测试购买不存在的皮肤失败"""
        self.shop.add_coins(1000)
        result = self.shop.purchase_skin("nonexistent_skin")
        self.assertFalse(result)

    def test_purchase_skin_signal(self):
        """测试购买皮肤时发射信号"""
        callback = MagicMock()
        self.shop.skin_purchased.connect(callback)
        self.shop.add_coins(200)
        self.shop.purchase_skin("cute")
        callback.assert_called_once_with("cute")

    def test_purchase_multiple_skins(self):
        """测试购买多个皮肤"""
        self.shop.add_coins(1000)
        self.shop.purchase_skin("cute")   # 100
        self.shop.purchase_skin("cool")   # 200
        self.assertEqual(self.shop.get_coins(), 700)
        self.assertFalse(self.shop.get_skin("cute").locked)
        self.assertFalse(self.shop.get_skin("cool").locked)

    # ---------- equip_skin 装备逻辑 ----------

    def test_equip_skin_success(self):
        """测试成功装备已解锁皮肤"""
        self.shop.add_coins(200)
        self.shop.purchase_skin("cute")
        result = self.shop.equip_skin("cute")
        self.assertTrue(result)
        self.assertEqual(self.shop.get_equipped_skin(), "cute")

    def test_equip_skin_locked(self):
        """测试装备锁定皮肤失败"""
        result = self.shop.equip_skin("cute")
        self.assertFalse(result)
        self.assertEqual(self.shop.get_equipped_skin(), "default")

    def test_equip_skin_nonexistent(self):
        """测试装备不存在的皮肤失败"""
        result = self.shop.equip_skin("nonexistent")
        self.assertFalse(result)

    def test_equip_skin_signal(self):
        """测试装备皮肤时发射信号"""
        callback = MagicMock()
        self.shop.skin_equipped.connect(callback)
        result = self.shop.equip_skin("default")  # default 已解锁
        self.assertTrue(result)
        callback.assert_called_once_with("default")

    def test_equip_default_skin(self):
        """测试装备默认皮肤"""
        result = self.shop.equip_skin("default")
        self.assertTrue(result)

    def test_switch_between_skins(self):
        """测试在多个已购买皮肤间切换"""
        self.shop.add_coins(500)
        self.shop.purchase_skin("cute")
        self.shop.purchase_skin("cool")

        self.shop.equip_skin("cute")
        self.assertEqual(self.shop.get_equipped_skin(), "cute")

        self.shop.equip_skin("cool")
        self.assertEqual(self.shop.get_equipped_skin(), "cool")

        self.shop.equip_skin("default")
        self.assertEqual(self.shop.get_equipped_skin(), "default")

    # ---------- 其他方法 ----------

    def test_is_skin_owned(self):
        """测试检查皮肤是否拥有"""
        self.assertFalse(self.shop.is_skin_owned("cute"))
        self.assertTrue(self.shop.is_skin_owned("default"))
        self.assertFalse(self.shop.is_skin_owned("nonexistent"))

    def test_get_skin_price(self):
        """测试获取皮肤价格"""
        self.assertEqual(self.shop.get_skin_price("cute"), 100)
        self.assertEqual(self.shop.get_skin_price("cool"), 200)
        self.assertEqual(self.shop.get_skin_price("nonexistent"), -1)

    def test_get_unlocked_skins(self):
        """测试获取已解锁皮肤"""
        unlocked = self.shop.get_unlocked_skins()
        self.assertIn("default", unlocked)
        self.assertNotIn("cute", unlocked)

    def test_get_locked_skins(self):
        """测试获取锁定皮肤"""
        locked = self.shop.get_locked_skins()
        self.assertNotIn("default", locked)
        self.assertIn("cute", locked)

    def test_get_shop_status(self):
        """测试获取商店状态"""
        status = self.shop.get_shop_status()
        self.assertIn("coins", status)
        self.assertIn("total_skins", status)
        self.assertIn("unlocked_skins", status)
        self.assertIn("equipped_skin", status)

    def test_spend_coins_success(self):
        """测试花费金币成功"""
        self.shop.add_coins(100)
        result = self.shop.spend_coins(60)
        self.assertTrue(result)
        self.assertEqual(self.shop.get_coins(), 40)

    def test_spend_coins_insufficient(self):
        """测试金币不足时花费失败"""
        self.shop.add_coins(50)
        result = self.shop.spend_coins(100)
        self.assertFalse(result)
        self.assertEqual(self.shop.get_coins(), 50)

    def test_get_rarity_color(self):
        """测试获取稀有度颜色"""
        self.assertEqual(self.shop.get_rarity_color("common"), "#aaaaaa")
        self.assertEqual(self.shop.get_rarity_color("legendary"), "#ff8000")

    def test_add_custom_skin(self):
        """测试添加自定义皮肤"""
        result = self.shop.add_custom_skin("my_skin", "我的皮肤", "自定义皮肤", 50)
        self.assertTrue(result)
        self.assertIn("my_skin", self.shop.get_all_skins())
        self.assertTrue(self.shop.get_skin("my_skin").locked)

    def test_add_custom_skin_duplicate(self):
        """测试添加重复皮肤失败"""
        result = self.shop.add_custom_skin("default", "重复", "重复", 0)
        self.assertFalse(result)

    def test_save_and_load(self):
        """测试皮肤商店数据保存和加载"""
        self.shop.add_coins(1000)
        result = self.shop.purchase_skin("cute")
        self.assertTrue(result, "购买可爱猫皮肤应该成功")
        self.shop.equip_skin("cute")

        shop2 = SkinShop(data_path=str(self.data_path))
        self.assertEqual(shop2.get_coins(), 900)  # 1000 - 100
        self.assertFalse(shop2.get_skin("cute").locked)
        self.assertEqual(shop2.get_equipped_skin(), "cute")


# ==================== 5. 完整交互流程测试 ====================

class TestFullInteractionFlow(unittest.TestCase):
    """完整交互流程测试 - 模拟 main.py 中的 on_click / _on_feed / _on_play 流程"""

    def setUp(self):
        self.tmp = TempDataManager("flow_")
        self.emotion = EmotionState(data_path=str(self.tmp.get_path("emotion.json")))
        self.growth = GrowthSystem(data_path=str(self.tmp.get_path("growth.json")))
        self.achievement = AchievementSystem(data_path=str(self.tmp.get_path("achievements.json")))
        self.skin_shop = SkinShop(data_path=str(self.tmp.get_path("skin_shop.json")))

    def tearDown(self):
        self.emotion.decay_timer.stop()
        self.tmp.cleanup()

    def _simulate_on_click(self):
        """模拟 main.py 中的 on_click() 流程"""
        # 1. 应用情绪效果
        self.emotion.apply_interaction("click")
        # 2. 添加经验值
        self.growth.add_interaction_exp("click")
        # 3. 更新成就统计
        self.achievement.increment_stat("total_clicks")
        self.achievement.check_time_achievements()
        # 4. 添加金币
        self.skin_shop.add_coins(1)

    def _simulate_on_feed(self):
        """模拟 main.py 中的 _on_feed() 流程"""
        # 1. 应用情绪效果
        self.emotion.apply_interaction("feed")
        # 2. 添加经验值
        self.growth.add_interaction_exp("feed")
        # 3. 更新成就统计
        self.achievement.increment_stat("total_feeds")
        # 4. 添加金币
        self.skin_shop.add_coins(2)

    def _simulate_on_play(self):
        """模拟 main.py 中的 _on_play() 流程"""
        # 1. 应用情绪效果
        self.emotion.apply_interaction("play")
        # 2. 添加经验值
        self.growth.add_interaction_exp("play")
        # 3. 更新成就统计
        self.achievement.increment_stat("total_plays")
        # 4. 添加金币
        self.skin_shop.add_coins(3)

    # ---------- on_click 流程测试 ----------

    def test_on_click_emotion_effect(self):
        """测试 on_click 流程的情绪效果"""
        old_happiness = self.emotion.get_value("happiness")
        old_affection = self.emotion.get_value("affection")
        self._simulate_on_click()
        self.assertEqual(self.emotion.get_value("happiness"), old_happiness + 5)
        self.assertEqual(self.emotion.get_value("affection"), old_affection + 3)

    def test_on_click_exp_gain(self):
        """测试 on_click 流程的经验值增长"""
        self._simulate_on_click()
        # click 给 5 经验
        self.assertEqual(self.growth.get_total_exp(), 5)

    def test_on_click_achievement_stat(self):
        """测试 on_click 流程的成就统计"""
        self._simulate_on_click()
        stats = self.achievement.get_stats()
        self.assertEqual(stats["total_clicks"], 1)

    def test_on_click_coins(self):
        """测试 on_click 流程的金币增长"""
        self._simulate_on_click()
        self.assertEqual(self.skin_shop.get_coins(), 1)

    def test_on_click_achievement_unlock(self):
        """测试 on_click 流程触发 '初次见面' 成就"""
        self._simulate_on_click()
        unlocked = self.achievement.get_unlocked_achievements()
        self.assertIn("first_click", unlocked)

    # ---------- _on_feed 流程测试 ----------

    def test_on_feed_emotion_effect(self):
        """测试 _on_feed 流程的情绪效果"""
        old_hunger = self.emotion.get_value("hunger")
        old_happiness = self.emotion.get_value("happiness")
        self._simulate_on_feed()
        self.assertEqual(self.emotion.get_value("hunger"), old_hunger + 30)
        self.assertEqual(self.emotion.get_value("happiness"), old_happiness + 5)

    def test_on_feed_exp_gain(self):
        """测试 _on_feed 流程的经验值增长"""
        self._simulate_on_feed()
        # feed 给 10 经验
        self.assertEqual(self.growth.get_total_exp(), 10)

    def test_on_feed_achievement_stat(self):
        """测试 _on_feed 流程的成就统计"""
        self._simulate_on_feed()
        stats = self.achievement.get_stats()
        self.assertEqual(stats["total_feeds"], 1)

    def test_on_feed_coins(self):
        """测试 _on_feed 流程的金币增长"""
        self._simulate_on_feed()
        self.assertEqual(self.skin_shop.get_coins(), 2)

    # ---------- _on_play 流程测试 ----------

    def test_on_play_emotion_effect(self):
        """测试 _on_play 流程的情绪效果"""
        old_happiness = self.emotion.get_value("happiness")
        old_energy = self.emotion.get_value("energy")
        old_affection = self.emotion.get_value("affection")
        self._simulate_on_play()
        self.assertEqual(self.emotion.get_value("happiness"), old_happiness + 15)
        self.assertEqual(self.emotion.get_value("energy"), old_energy - 20)
        self.assertEqual(self.emotion.get_value("affection"), old_affection + 10)

    def test_on_play_exp_gain(self):
        """测试 _on_play 流程的经验值增长"""
        self._simulate_on_play()
        # play 给 15 经验
        self.assertEqual(self.growth.get_total_exp(), 15)

    def test_on_play_achievement_stat(self):
        """测试 _on_play 流程的成就统计"""
        self._simulate_on_play()
        stats = self.achievement.get_stats()
        self.assertEqual(stats["total_plays"], 1)

    def test_on_play_coins(self):
        """测试 _on_play 流程的金币增长"""
        self._simulate_on_play()
        self.assertEqual(self.skin_shop.get_coins(), 3)

    # ---------- 综合流程测试 ----------

    def test_mixed_interactions(self):
        """测试混合多种互动的综合流程"""
        # 执行多种互动
        self._simulate_on_click()
        self._simulate_on_click()
        self._simulate_on_feed()
        self._simulate_on_play()

        # 验证经验值: 5*2 + 10 + 15 = 35
        self.assertEqual(self.growth.get_total_exp(), 35)

        # 验证金币: 1*2 + 2 + 3 = 7
        self.assertEqual(self.skin_shop.get_coins(), 7)

        # 验证成就统计
        stats = self.achievement.get_stats()
        self.assertEqual(stats["total_clicks"], 2)
        self.assertEqual(stats["total_feeds"], 1)
        self.assertEqual(stats["total_plays"], 1)

    def test_click_100_times_unlock_master(self):
        """测试点击100次解锁摸头大师成就"""
        for _ in range(100):
            self._simulate_on_click()

        unlocked = self.achievement.get_unlocked_achievements()
        self.assertIn("first_click", unlocked)
        self.assertIn("click_master", unlocked)

        # 验证金币: 100 * 1 = 100
        self.assertEqual(self.skin_shop.get_coins(), 100)

    def test_feed_then_purchase_skin(self):
        """测试喂食赚金币后购买皮肤"""
        # 喂食50次，赚 50*2=100 金币
        for _ in range(50):
            self._simulate_on_feed()

        # 验证有足够金币购买 cute 皮肤 (100 金币)
        self.assertEqual(self.skin_shop.get_coins(), 100)

        # 购买 cute 皮肤
        result = self.skin_shop.purchase_skin("cute")
        self.assertTrue(result)
        self.assertEqual(self.skin_shop.get_coins(), 0)
        self.assertFalse(self.skin_shop.get_skin("cute").locked)

    def test_play_then_level_up(self):
        """测试玩耍获得足够经验后升级"""
        # 1级需要 100 经验，play 给 15 经验
        # 需要 7 次 play = 105 经验
        for _ in range(7):
            self._simulate_on_play()

        self.assertEqual(self.growth.get_level(), 2)

    def test_full_lifecycle(self):
        """测试完整的生命周期：互动 -> 升级 -> 购买皮肤 -> 装备"""
        # 大量互动
        for _ in range(10):
            self._simulate_on_click()
        for _ in range(5):
            self._simulate_on_feed()
        for _ in range(5):
            self._simulate_on_play()

        # 验证总金币: 10*1 + 5*2 + 5*3 = 35
        self.assertEqual(self.skin_shop.get_coins(), 35)

        # 验证总经验: 10*5 + 5*10 + 5*15 = 175
        self.assertEqual(self.growth.get_total_exp(), 175)

        # 验证成就
        unlocked = self.achievement.get_unlocked_achievements()
        self.assertIn("first_click", unlocked)

        # 继续互动赚金币购买皮肤
        for _ in range(33):
            self._simulate_on_click()
        # 现在有 35 + 33 = 68 金币，再加点
        for _ in range(16):
            self._simulate_on_click()
        # 总共 35 + 49 = 84 金币，再加一些
        for _ in range(16):
            self._simulate_on_click()
        # 84 + 16 = 100 金币
        self.assertEqual(self.skin_shop.get_coins(), 100)

        # 购买 cute 皮肤
        result = self.skin_shop.purchase_skin("cute")
        self.assertTrue(result)

        # 装备 cute 皮肤
        result = self.skin_shop.equip_skin("cute")
        self.assertTrue(result)
        self.assertEqual(self.skin_shop.get_equipped_skin(), "cute")


# ==================== 运行入口 ====================

if __name__ == "__main__":
    print("=" * 60)
    print("  CodeNoNo 桌宠 - 功能测试")
    print("=" * 60)
    print()

    # 使用 verbosity=2 显示详细测试信息
    unittest.main(verbosity=2)
