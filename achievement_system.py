"""
成就系统模块
管理成就的定义、解锁、展示和奖励
"""

import json
import os
import time
from datetime import datetime, date
from pathlib import Path
from PyQt5.QtCore import QObject, pyqtSignal


class Achievement:
    """成就类"""

    def __init__(self, achievement_id, name, description, icon="🏆",
                 category="general", condition=None, reward=None):
        self.id = achievement_id
        self.name = name
        self.description = description
        self.icon = icon
        self.category = category
        self.condition = condition or {}
        self.reward = reward or {}

        # 状态
        self.unlocked = False
        self.unlock_time = None
        self.progress = 0

    def check_unlock(self, stats):
        """检查是否满足解锁条件"""
        if self.unlocked:
            return False

        for key, required_value in self.condition.items():
            current_value = stats.get(key, 0)
            if current_value < required_value:
                return False

        return True

    def unlock(self):
        """解锁成就"""
        if self.unlocked:
            return False

        self.unlocked = True
        self.unlock_time = time.strftime("%Y-%m-%d %H:%M:%S")
        return True

    def update_progress(self, stats):
        """更新进度"""
        if self.unlocked:
            self.progress = 100
            return

        if not self.condition:
            self.progress = 0
            return

        total_progress = 0
        for key, required_value in self.condition.items():
            current_value = stats.get(key, 0)
            progress = min(100, (current_value / required_value) * 100)
            total_progress += progress

        self.progress = total_progress / len(self.condition)

    def to_dict(self):
        """转换为字典"""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "icon": self.icon,
            "category": self.category,
            "condition": self.condition,
            "reward": self.reward,
            "unlocked": self.unlocked,
            "unlock_time": self.unlock_time,
            "progress": self.progress,
        }

    @classmethod
    def from_dict(cls, data):
        """从字典创建"""
        achievement = cls(
            achievement_id=data["id"],
            name=data["name"],
            description=data["description"],
            icon=data.get("icon", "🏆"),
            category=data.get("category", "general"),
            condition=data.get("condition", {}),
            reward=data.get("reward", {}),
        )
        achievement.unlocked = data.get("unlocked", False)
        achievement.unlock_time = data.get("unlock_time")
        achievement.progress = data.get("progress", 0)
        return achievement


class AchievementSystem(QObject):
    """成就系统"""

    # 信号
    achievement_unlocked = pyqtSignal(dict)  # 成就解锁信号
    achievement_progress = pyqtSignal(str, float)  # 进度更新信号

    # 成就分类
    CATEGORIES = {
        "interaction": "互动成就",
        "growth": "成长成就",
        "time": "时间成就",
        "special": "特殊成就",
    }

    # 默认成就定义
    DEFAULT_ACHIEVEMENTS = {
        # 互动成就
        "first_click": {
            "name": "初次见面",
            "description": "第一次点击桌宠",
            "icon": "👆",
            "category": "interaction",
            "condition": {"total_clicks": 1},
            "reward": {"exp": 10},
        },
        "click_master": {
            "name": "摸头大师",
            "description": "点击桌宠100次",
            "icon": "🤚",
            "category": "interaction",
            "condition": {"total_clicks": 100},
            "reward": {"exp": 50},
        },
        "feed_lover": {
            "name": "美食家",
            "description": "喂食桌宠50次",
            "icon": "🍖",
            "category": "interaction",
            "condition": {"total_feeds": 50},
            "reward": {"exp": 30},
        },
        "play_partner": {
            "name": "玩耍伙伴",
            "description": "和桌宠玩耍30次",
            "icon": "🎾",
            "category": "interaction",
            "condition": {"total_plays": 30},
            "reward": {"exp": 30},
        },
        "chat_friend": {
            "name": "聊天好友",
            "description": "和桌宠对话20次",
            "icon": "💬",
            "category": "interaction",
            "condition": {"total_talks": 20},
            "reward": {"exp": 20},
        },

        # 成长成就
        "level_5": {
            "name": "初出茅庐",
            "description": "达到5级",
            "icon": "⭐",
            "category": "growth",
            "condition": {"level": 5},
            "reward": {"exp": 20},
        },
        "level_10": {
            "name": "小有成就",
            "description": "达到10级",
            "icon": "🌟",
            "category": "growth",
            "condition": {"level": 10},
            "reward": {"exp": 50},
        },
        "level_20": {
            "name": "经验丰富",
            "description": "达到20级",
            "icon": "💫",
            "category": "growth",
            "condition": {"level": 20},
            "reward": {"exp": 100},
        },
        "level_50": {
            "name": "超能猫",
            "description": "达到50级",
            "icon": "🌈",
            "category": "growth",
            "condition": {"level": 50},
            "reward": {"exp": 200},
        },

        # 时间成就
        "first_day": {
            "name": "第一天",
            "description": "和桌宠度过第一天",
            "icon": "📅",
            "category": "time",
            "condition": {"days_together": 1},
            "reward": {"exp": 10},
        },
        "week_together": {
            "name": "一周伙伴",
            "description": "和桌宠度过一周",
            "icon": "📆",
            "category": "time",
            "condition": {"days_together": 7},
            "reward": {"exp": 50},
        },
        "month_together": {
            "name": "月度好友",
            "description": "和桌宠度过一个月",
            "icon": "🎌",
            "category": "time",
            "condition": {"days_together": 30},
            "reward": {"exp": 100},
        },
        "streak_7": {
            "name": "连续登录",
            "description": "连续登录7天",
            "icon": "🔥",
            "category": "time",
            "condition": {"daily_streak": 7},
            "reward": {"exp": 50},
        },

        # 特殊成就
        "early_bird": {
            "name": "早起鸟",
            "description": "在早上6点前和桌宠互动",
            "icon": "🐦",
            "category": "special",
            "condition": {"early_interactions": 1},
            "reward": {"exp": 20},
        },
        "night_owl": {
            "name": "夜猫子",
            "description": "在晚上12点后和桌宠互动",
            "icon": "🦉",
            "category": "special",
            "condition": {"late_interactions": 1},
            "reward": {"exp": 20},
        },
        "mood_master": {
            "name": "情绪大师",
            "description": "让桌宠达到最开心状态",
            "icon": "😊",
            "category": "special",
            "condition": {"max_happiness": 100},
            "reward": {"exp": 30},
        },
    }

    def __init__(self, data_path=None, parent=None):
        super().__init__(parent)

        # 数据路径
        if data_path:
            self.data_path = Path(data_path)
        else:
            self.data_path = Path(__file__).parent / "data" / "achievements.json"

        # 成就字典
        self.achievements = {}

        # 统计数据
        self.stats = {
            "total_clicks": 0,
            "total_feeds": 0,
            "total_plays": 0,
            "total_talks": 0,
            "days_together": 0,
            "daily_streak": 0,
            "early_interactions": 0,
            "late_interactions": 0,
            "max_happiness": 0,
            "level": 1,
        }

        # 加载数据
        self._load_data()

    def _load_data(self):
        """加载数据"""
        # 先创建所有默认成就
        for achievement_id, config in self.DEFAULT_ACHIEVEMENTS.items():
            self.achievements[achievement_id] = Achievement(
                achievement_id=achievement_id,
                **config
            )

        # 再加载保存的状态覆盖默认值
        if self.data_path.exists():
            try:
                with open(self.data_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                # 加载成就状态（覆盖默认成就）
                if "achievements" in data:
                    for achievement_id, achievement_data in data["achievements"].items():
                        if achievement_id in self.achievements:
                            self.achievements[achievement_id] = Achievement.from_dict(achievement_data)

                # 加载统计
                if "stats" in data:
                    self.stats.update(data["stats"])

            except Exception as e:
                print(f"[Achievement] 加载数据失败: {e}")

        # --- 修复 days_together：根据首次见面日期计算 ---
        today = date.today()
        today_str = today.isoformat()

        first_seen = self.stats.get("first_seen_date")
        if first_seen:
            try:
                first_seen_date = date.fromisoformat(first_seen)
                self.stats["days_together"] = (today - first_seen_date).days + 1
            except (ValueError, TypeError):
                # 日期格式异常，重置为今天
                self.stats["first_seen_date"] = today_str
                self.stats["days_together"] = 1
        else:
            # 首次运行，记录今天为首次见面日期
            self.stats["first_seen_date"] = today_str
            self.stats["days_together"] = 1

        # --- 修复 daily_streak：根据上次登录日期计算连续天数 ---
        last_login = self.stats.get("last_login_date")
        if last_login:
            try:
                last_login_date = date.fromisoformat(last_login)
                diff = (today - last_login_date).days
                if diff == 0:
                    # 今天已经登录过，不修改 streak
                    pass
                elif diff == 1:
                    # 连续登录，streak +1
                    self.stats["daily_streak"] = self.stats.get("daily_streak", 0) + 1
                else:
                    # 中断了，重置为 1
                    self.stats["daily_streak"] = 1
            except (ValueError, TypeError):
                self.stats["daily_streak"] = 1
        else:
            # 首次运行
            self.stats["daily_streak"] = 1

        # 记录今天为最后登录日期
        self.stats["last_login_date"] = today_str

        # 更新后保存一次，确保时间戳字段被持久化
        self._save_data()

    def _save_data(self):
        """保存数据（原子写入，防止数据丢失）"""
        tmp_path = str(self.data_path) + '.tmp'
        try:
            self.data_path.parent.mkdir(parents=True, exist_ok=True)
            data = {
                "achievements": {aid: a.to_dict() for aid, a in self.achievements.items()},
                "stats": self.stats,
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            }
            with open(tmp_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            os.replace(tmp_path, self.data_path)
        except Exception as e:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
            print(f"[Achievement] 保存数据失败: {e}")

    def update_stats(self, **kwargs):
        """更新统计数据"""
        for key, value in kwargs.items():
            if key in self.stats:
                if isinstance(value, (int, float)):
                    self.stats[key] = max(self.stats[key], value)
                else:
                    self.stats[key] = value

        # 检查成就解锁
        try:
            self._check_achievements()
        except Exception as e:
            print(f"[Achievement] 检查成就时出错: {e}")
        finally:
            # 保存数据
            self._save_data()

    def increment_stat(self, stat_name, amount=1):
        """增加统计数据"""
        if stat_name in self.stats:
            self.stats[stat_name] += amount
            try:
                self._check_achievements()
            except Exception as e:
                print(f"[Achievement] 检查成就时出错: {e}")
            finally:
                self._save_data()

    def update_happiness(self, happiness_value):
        """更新最大幸福度记录（用于情绪大师成就）

        Args:
            happiness_value: 当前幸福度值（0-100）
        """
        if happiness_value > self.stats.get("max_happiness", 0):
            self.stats["max_happiness"] = happiness_value
            try:
                self._check_achievements()
            except Exception as e:
                print(f"[Achievement] 检查成就时出错: {e}")
            finally:
                self._save_data()

    def _check_achievements(self):
        """检查成就解锁"""
        for achievement_id, achievement in self.achievements.items():
            try:
                if achievement.check_unlock(self.stats):
                    achievement.unlock()
                    self.achievement_unlocked.emit(achievement.to_dict())

                # 更新进度
                achievement.update_progress(self.stats)
                self.achievement_progress.emit(achievement_id, achievement.progress)
            except Exception as e:
                print(f"[Achievement] 检查成就 {achievement_id} 时出错: {e}")
                continue

    def get_achievement(self, achievement_id):
        """获取成就"""
        return self.achievements.get(achievement_id)

    def get_all_achievements(self):
        """获取所有成就"""
        return {aid: a.to_dict() for aid, a in self.achievements.items()}

    def get_unlocked_achievements(self):
        """获取已解锁的成就"""
        return {aid: a.to_dict() for aid, a in self.achievements.items() if a.unlocked}

    def get_locked_achievements(self):
        """获取未解锁的成就"""
        return {aid: a.to_dict() for aid, a in self.achievements.items() if not a.unlocked}

    def get_achievements_by_category(self, category):
        """按分类获取成就"""
        return {aid: a.to_dict() for aid, a in self.achievements.items()
                if a.category == category}

    def get_progress(self):
        """获取整体进度"""
        total = len(self.achievements)
        unlocked = sum(1 for a in self.achievements.values() if a.unlocked)
        return {
            "total": total,
            "unlocked": unlocked,
            "percentage": (unlocked / total * 100) if total > 0 else 0,
        }

    def get_stats(self):
        """获取统计数据"""
        return self.stats.copy()

    def check_time_achievements(self):
        """检查时间相关成就"""
        now = datetime.now()

        # 检查早起成就（早上5-7点）
        if 5 <= now.hour < 7:
            self.increment_stat("early_interactions")

        # 检查晚睡成就（凌晨0-5点或晚上22-24点）
        if now.hour < 5 or now.hour >= 22:
            self.increment_stat("late_interactions")

    def reset_achievement(self, achievement_id):
        """重置成就"""
        if achievement_id in self.achievements:
            self.achievements[achievement_id].unlocked = False
            self.achievements[achievement_id].unlock_time = None
            self.achievements[achievement_id].progress = 0
            self._save_data()
            return True
        return False

    def reset_all_achievements(self):
        """重置所有成就"""
        for achievement in self.achievements.values():
            achievement.unlocked = False
            achievement.unlock_time = None
            achievement.progress = 0
        self._save_data()

    def get_status(self):
        """获取系统状态"""
        progress = self.get_progress()
        return {
            "total_achievements": progress["total"],
            "unlocked_achievements": progress["unlocked"],
            "completion_percentage": progress["percentage"],
            "stats": self.stats,
        }


# 测试代码
if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QLabel, QPushButton, QProgressBar

    app = QApplication(sys.argv)

    # 创建主窗口
    window = QMainWindow()
    window.setWindowTitle("成就系统测试")
    window.setGeometry(100, 100, 500, 400)

    # 创建中心部件
    central = QWidget()
    layout = QVBoxLayout(central)

    # 创建成就系统
    achievement_system = AchievementSystem()

    # 显示信息
    progress_label = QLabel("成就进度: 0/0")
    layout.addWidget(progress_label)

    progress_bar = QProgressBar()
    progress_bar.setRange(0, 100)
    layout.addWidget(progress_bar)

    stats_label = QLabel("统计数据")
    layout.addWidget(stats_label)

    # 更新显示
    def update_display():
        progress = achievement_system.get_progress()
        progress_label.setText(f"成就进度: {progress['unlocked']}/{progress['total']}")
        progress_bar.setValue(int(progress["percentage"]))

        stats = achievement_system.get_stats()
        stats_text = f"点击: {stats['total_clicks']} | 喂食: {stats['total_feeds']} | 玩耍: {stats['total_plays']}"
        stats_label.setText(stats_text)

    # 按钮
    def add_click():
        achievement_system.increment_stat("total_clicks")
        update_display()

    def add_feed():
        achievement_system.increment_stat("total_feeds")
        update_display()

    click_btn = QPushButton("模拟点击 (+1)")
    click_btn.clicked.connect(add_click)
    layout.addWidget(click_btn)

    feed_btn = QPushButton("模拟喂食 (+1)")
    feed_btn.clicked.connect(add_feed)
    layout.addWidget(feed_btn)

    # 连接信号
    achievement_system.achievement_unlocked.connect(
        lambda data: print(f"成就解锁: {data['name']}")
    )

    update_display()

    window.setCentralWidget(central)
    window.show()

    sys.exit(app.exec())
