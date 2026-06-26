"""
成长系统模块
管理桌宠的等级、经验值、成长阶段和成长奖励
"""

import json
import os
import time
from pathlib import Path
from PyQt5.QtCore import QObject, pyqtSignal


class GrowthSystem(QObject):
    """成长系统"""

    # 信号
    level_up = pyqtSignal(int, dict)      # (新等级, 奖励)
    exp_gained = pyqtSignal(int, str)      # (经验值增量, 原因)
    stage_changed = pyqtSignal(str)        # 成长阶段变化

    # 成长阶段定义
    STAGES = {
        "baby":    {"name": "幼猫期", "level_range": (1, 5),  "description": "刚出生的小猫，需要悉心照料"},
        "child":   {"name": "少猫期", "level_range": (6, 15), "description": "活泼好动的小猫，充满好奇心"},
        "teen":    {"name": "青年期", "level_range": (16, 30), "description": "开始独立，有自己的想法"},
        "adult":   {"name": "成猫期", "level_range": (31, 50), "description": "成熟稳重，可以照顾别人了"},
        "senior":  {"name": "超能猫", "level_range": (51, 999), "description": "传说中的超能猫，无所不能！"},
    }

    # 等级经验值需求（每级所需经验值）
    LEVEL_EXP_REQUIREMENTS = {
        # 基础公式: level * 100 + (level - 1) * 50
        # 1级: 100, 2级: 250, 3级: 450, ...
    }

    # 经验值获取方式
    EXP_SOURCES = {
        "click":    {"base": 5,  "description": "点击互动"},
        "feed":     {"base": 10, "description": "喂食"},
        "play":     {"base": 15, "description": "玩耍"},
        "talk":     {"base": 20, "description": "对话"},
        "pet":      {"base": 8,  "description": "摸头"},
        "wave":     {"base": 5,  "description": "打招呼"},
        "sleep":    {"base": 3,  "description": "休息"},
        "daily":    {"base": 30, "description": "每日登录"},
        "streak":   {"base": 50, "description": "连续登录"},
        "achievement": {"base": 100, "description": "达成成就"},
    }

    # 等级奖励
    LEVEL_REWARDS = {
        5:  {"skin": "cute", "message": "解锁新皮肤：可爱猫"},
        10: {"animation": "dance", "message": "解锁新动画：跳舞"},
        15: {"skin": "cool", "message": "解锁新皮肤：酷猫"},
        20: {"feature": "advanced_chat", "message": "解锁高级对话"},
        30: {"skin": "royal", "message": "解锁新皮肤：皇家猫"},
        50: {"title": "super_cat", "message": "获得称号：超能猫"},
    }

    def __init__(self, data_path=None, parent=None):
        super().__init__(parent)

        # 数据存储路径
        if data_path:
            self.data_path = Path(data_path)
        else:
            self.data_path = Path(__file__).parent / "data" / "growth.json"

        # 等级和经验值
        self.level = 1
        self.exp = 0
        self.total_exp = 0

        # 统计数据
        self.stats = {
            "total_interactions": 0,
            "total_feeds": 0,
            "total_plays": 0,
            "total_talks": 0,
            "daily_streak": 0,
            "last_login_date": None,
            "first_login_date": None,
        }

        # 成就列表
        self.achievements = []

        # 加载保存的数据
        self.load()

        # 计算当前等级所需经验值
        self._update_level()

    def get_level(self):
        """获取当前等级"""
        return self.level

    def get_exp(self):
        """获取当前经验值"""
        return self.exp

    def get_total_exp(self):
        """获取总经验值"""
        return self.total_exp

    def get_exp_to_next_level(self):
        """获取升级所需经验值"""
        return self._get_exp_requirement(self.level) - self.exp

    def get_exp_progress(self):
        """获取升级进度（0-100）"""
        requirement = self._get_exp_requirement(self.level)
        if requirement <= 0:
            return 100
        return min(100, (self.exp / requirement) * 100)

    def get_stage(self):
        """获取当前成长阶段"""
        for stage_id, stage_info in self.STAGES.items():
            min_level, max_level = stage_info["level_range"]
            if min_level <= self.level <= max_level:
                return stage_id
        return "baby"

    def get_stage_name(self):
        """获取当前成长阶段名称"""
        stage = self.get_stage()
        return self.STAGES[stage]["name"]

    def get_stage_description(self):
        """获取当前成长阶段描述"""
        stage = self.get_stage()
        return self.STAGES[stage]["description"]

    def add_exp(self, amount, reason=""):
        """添加经验值（只接受正数）"""
        if amount <= 0:
            return
        old_level = self.level
        self.exp += amount
        self.total_exp += amount

        # 更新统计（只在真正的用户互动时递增total_interactions）
        user_interactions = {"click", "feed", "play", "talk", "pet", "wave"}
        if reason in user_interactions:
            self.stats["total_interactions"] += 1
        if reason == "feed":
            self.stats["total_feeds"] += 1
        elif reason == "play":
            self.stats["total_plays"] += 1
        elif reason == "talk":
            self.stats["total_talks"] += 1

        # 发送信号
        self.exp_gained.emit(amount, reason)

        # 检查升级
        self._check_level_up(old_level)

        # 保存数据
        self.save()

    def add_interaction_exp(self, interaction_type):
        """根据互动类型添加经验值"""
        if interaction_type in self.EXP_SOURCES:
            exp_data = self.EXP_SOURCES[interaction_type]
            self.add_exp(exp_data["base"], interaction_type)

    def _get_exp_requirement(self, level):
        """获取指定等级所需经验值"""
        if level in self.LEVEL_EXP_REQUIREMENTS:
            return self.LEVEL_EXP_REQUIREMENTS[level]

        # 计算经验值需求
        # 基础公式: level * 100 + (level - 1) * 50
        requirement = level * 100 + (level - 1) * 50

        # 缓存计算结果
        self.LEVEL_EXP_REQUIREMENTS[level] = requirement

        return requirement

    def _check_level_up(self, old_level):
        """检查是否升级（上限999级）"""
        MAX_LEVEL = 999
        while self.level < MAX_LEVEL:
            requirement = self._get_exp_requirement(self.level)
            if self.exp >= requirement:
                self.exp -= requirement
                self.level += 1

                # 检查成长阶段变化
                old_stage = self._get_stage_for_level(old_level)
                new_stage = self._get_stage_for_level(self.level)
                if old_stage != new_stage:
                    self.stage_changed.emit(new_stage)

                # 检查等级奖励并发送升级信号
                reward = self.LEVEL_REWARDS.get(self.level, {})
                self.level_up.emit(self.level, reward)
            else:
                break

    def _get_stage_for_level(self, level):
        """获取指定等级的成长阶段"""
        for stage_id, stage_info in self.STAGES.items():
            min_level, max_level = stage_info["level_range"]
            if min_level <= level <= max_level:
                return stage_id
        return "baby"

    def _update_level(self):
        """更新等级（加载数据后）"""
        # 确保等级和经验值一致
        while True:
            requirement = self._get_exp_requirement(self.level)
            if self.exp >= requirement:
                self.exp -= requirement
                self.level += 1
            else:
                break

    def check_daily_login(self):
        """检查每日登录"""
        today = time.strftime("%Y-%m-%d")
        last_login = self.stats.get("last_login_date")

        if last_login == today:
            return False

        # 更新连续登录天数
        if last_login:
            last_date = time.strptime(last_login, "%Y-%m-%d")
            today_date = time.strptime(today, "%Y-%m-%d")
            last_timestamp = time.mktime(last_date)
            today_timestamp = time.mktime(today_date)
            days_diff = (today_timestamp - last_timestamp) / 86400

            # 使用容差比较浮点数，避免精度问题
            if abs(days_diff - 1) < 0.1:
                self.stats["daily_streak"] += 1
            elif days_diff > 1:
                self.stats["daily_streak"] = 1
        else:
            self.stats["daily_streak"] = 1
            self.stats["first_login_date"] = today

        self.stats["last_login_date"] = today

        # 添加每日登录经验
        self.add_exp(self.EXP_SOURCES["daily"]["base"], "daily")

        # 连续登录奖励
        if self.stats["daily_streak"] >= 7:
            self.add_exp(self.EXP_SOURCES["streak"]["base"], "streak")

        self.save()
        return True

    def get_stats(self):
        """获取统计数据"""
        return self.stats.copy()

    def get_achievements(self):
        """获取成就列表"""
        return self.achievements.copy()

    def unlock_achievement(self, achievement_id):
        """解锁成就"""
        if achievement_id not in self.achievements:
            self.achievements.append(achievement_id)
            self.add_exp(self.EXP_SOURCES["achievement"]["base"], "achievement")
            self.save()
            return True
        return False

    def save(self):
        """保存成长数据（原子写入，防止数据丢失）"""
        tmp_path = str(self.data_path) + '.tmp'
        try:
            self.data_path.parent.mkdir(parents=True, exist_ok=True)
            data = {
                "level": self.level,
                "exp": self.exp,
                "total_exp": self.total_exp,
                "stats": self.stats,
                "achievements": self.achievements,
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            }
            with open(tmp_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            os.replace(tmp_path, self.data_path)
        except Exception as e:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
            print(f"[Growth] 保存失败: {e}")

    def load(self):
        """加载成长数据"""
        if not self.data_path.exists():
            return False

        try:
            with open(self.data_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            self.level = data.get("level", 1)
            self.exp = data.get("exp", 0)
            self.total_exp = data.get("total_exp", 0)
            self.stats = data.get("stats", self.stats)
            self.achievements = data.get("achievements", [])

            return True
        except Exception as e:
            print(f"[Growth] 加载失败: {e}")
            return False

    def reset(self):
        """重置成长数据"""
        self.level = 1
        self.exp = 0
        self.total_exp = 0
        self.stats = {
            "total_interactions": 0,
            "total_feeds": 0,
            "total_plays": 0,
            "total_talks": 0,
            "daily_streak": 0,
            "last_login_date": None,
            "first_login_date": None,
        }
        self.achievements = []
        self.save()

    def get_debug_info(self):
        """获取调试信息"""
        return {
            "level": self.level,
            "exp": self.exp,
            "total_exp": self.total_exp,
            "stage": self.get_stage_name(),
            "exp_to_next": self.get_exp_to_next_level(),
            "exp_progress": f"{self.get_exp_progress():.1f}%",
            "stats": self.stats,
        }


# 测试代码
if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QLabel, QPushButton

    app = QApplication(sys.argv)

    # 创建主窗口
    window = QMainWindow()
    window.setWindowTitle("成长系统测试")
    window.setGeometry(100, 100, 400, 400)

    # 创建中心部件
    central = QWidget()
    layout = QVBoxLayout(central)

    # 创建成长系统
    growth = GrowthSystem()

    # 显示信息
    level_label = QLabel(f"等级: {growth.get_level()}")
    level_label.setStyleSheet("font-size: 18px; font-weight: bold;")
    layout.addWidget(level_label)

    stage_label = QLabel(f"阶段: {growth.get_stage_name()}")
    layout.addWidget(stage_label)

    exp_label = QLabel(f"经验值: {growth.get_exp()} / {growth.get_exp_to_next_level()}")
    layout.addWidget(exp_label)

    progress_label = QLabel(f"进度: {growth.get_exp_progress():.1f}%")
    layout.addWidget(progress_label)

    total_label = QLabel(f"总经验: {growth.get_total_exp()}")
    layout.addWidget(total_label)

    # 更新显示函数
    def update_display():
        level_label.setText(f"等级: {growth.get_level()}")
        stage_label.setText(f"阶段: {growth.get_stage_name()}")
        exp_label.setText(f"经验值: {growth.get_exp()} / {growth.get_exp_to_next_level()}")
        progress_label.setText(f"进度: {growth.get_exp_progress():.1f}%")
        total_label.setText(f"总经验: {growth.get_total_exp()}")

    # 连接信号
    growth.exp_gained.connect(lambda: update_display())
    growth.level_up.connect(lambda level, reward: update_display())

    # 添加经验按钮
    for source in ["click", "feed", "play", "talk"]:
        btn = QPushButton(f"+{growth.EXP_SOURCES[source]['base']} EXP ({source})")
        btn.clicked.connect(lambda checked, s=source: growth.add_interaction_exp(s))
        layout.addWidget(btn)

    # 重置按钮
    reset_btn = QPushButton("重置")
    reset_btn.clicked.connect(lambda: (growth.reset(), update_display()))
    layout.addWidget(reset_btn)

    window.setCentralWidget(central)
    window.show()

    sys.exit(app.exec())
