"""
随机事件系统
随机触发各种事件，增加趣味性
"""

import json
import os
import random
import time
from pathlib import Path
from PyQt5.QtCore import QObject, QTimer, pyqtSignal


class RandomEvent:
    """随机事件"""

    def __init__(self, event_id, name, description, probability=0.1,
                 conditions=None, effects=None, icon="✨", category="neutral"):
        self.id = event_id
        self.name = name
        self.description = description
        self.probability = probability
        self.conditions = conditions or {}
        self.effects = effects or {}
        self.icon = icon
        self.category = category

    def can_trigger(self, stats):
        """检查是否满足触发条件"""
        for key, required in self.conditions.items():
            current = stats.get(key, 0)
            if isinstance(required, (list, tuple)):
                if not (required[0] <= current <= required[1]):
                    return False
            elif current < required:
                return False
        return True

    def should_trigger(self):
        """检查是否应该触发（基于概率）"""
        return random.random() < self.probability


class RandomEventSystem(QObject):
    """随机事件系统"""

    # 信号
    event_triggered = pyqtSignal(dict)  # 事件触发信号

    # 默认随机事件
    DEFAULT_EVENTS = {
        # 正面事件
        "find_treasure": {
            "name": "发现宝物",
            "description": "我发现了一个宝物！",
            "probability": 0.05,
            "conditions": {"happiness": (50, 100)},
            "effects": {"happiness": +20, "coins": +20},
            "icon": "💎",
            "category": "positive",
        },
        "make_friend": {
            "name": "交到朋友",
            "description": "我交到了一个新朋友！",
            "probability": 0.03,
            "conditions": {"affection": (60, 100)},
            "effects": {"affection": +15, "exp": +30},
            "icon": "🤝",
            "category": "positive",
        },
        "learn_skill": {
            "name": "学会技能",
            "description": "我学会了一个新技能！",
            "probability": 0.02,
            "conditions": {"level": 5},
            "effects": {"exp": +50, "happiness": +10},
            "icon": "📚",
            "category": "positive",
        },
        "find_food": {
            "name": "发现食物",
            "description": "我发现了好吃的！",
            "probability": 0.08,
            "conditions": {"hunger": (0, 50)},
            "effects": {"hunger": +30, "happiness": +10},
            "icon": "🍖",
            "category": "positive",
        },
        "lucky": {
            "name": "幸运时刻",
            "description": "今天运气真好！",
            "probability": 0.04,
            "conditions": {},
            "effects": {"coins": +50, "happiness": +20},
            "icon": "🍀",
            "category": "positive",
        },

        # 负面事件
        "feel_sick": {
            "name": "身体不适",
            "description": "我有点不舒服...",
            "probability": 0.06,
            "conditions": {"hunger": (0, 30)},
            "effects": {"happiness": -15, "energy": -20},
            "icon": "🤒",
            "category": "negative",
        },
        "have_nightmare": {
            "name": "做噩梦",
            "description": "我做了个噩梦...",
            "probability": 0.04,
            "conditions": {"happiness": (0, 40)},
            "effects": {"happiness": -10, "energy": -10},
            "icon": "😴",
            "category": "negative",
        },
        "miss_you": {
            "name": "想念你",
            "description": "我好想你...",
            "probability": 0.05,
            "conditions": {"affection": (0, 30)},
            "effects": {"happiness": -5, "affection": +10},
            "icon": "🥺",
            "category": "negative",
        },

        # 中性事件
        "see_butterfly": {
            "name": "看到蝴蝶",
            "description": "看！有蝴蝶！",
            "probability": 0.06,
            "conditions": {},
            "effects": {"happiness": +5, "curiosity": +10},
            "icon": "🦋",
            "category": "neutral",
        },
        "weather_rain": {
            "name": "下雨了",
            "description": "下雨了，好凉快~",
            "probability": 0.05,
            "conditions": {},
            "effects": {"happiness": +5},
            "icon": "🌧️",
            "category": "neutral",
        },
        "weather_sun": {
            "name": "出太阳了",
            "description": "太阳出来了！",
            "probability": 0.05,
            "conditions": {},
            "effects": {"happiness": +10, "energy": +5},
            "icon": "☀️",
            "category": "neutral",
        },
        "see_star": {
            "name": "看到星星",
            "description": "今晚的星星好美~",
            "probability": 0.04,
            "conditions": {},
            "effects": {"happiness": +5},
            "icon": "⭐",
            "category": "neutral",
        },
        "hear_music": {
            "name": "听到音乐",
            "description": "我听到好听的音乐~",
            "probability": 0.05,
            "conditions": {},
            "effects": {"happiness": +10},
            "icon": "🎵",
            "category": "neutral",
        },
    }

    def __init__(self, data_path=None, parent=None):
        super().__init__(parent)

        # 数据路径
        if data_path:
            self.data_path = Path(data_path)
        else:
            self.data_path = Path(__file__).parent / "data" / "random_events.json"

        # 事件字典
        self.events = {}

        # 事件历史
        self.event_history = []

        # 统计数据
        self.stats = {}

        # 上次触发时间
        self.last_trigger_time = 0

        # 触发间隔（秒）
        self.min_interval = 300  # 5分钟
        self.max_interval = 1800  # 30分钟

        # 加载数据
        self._load_data()

        # 触发定时器
        self.trigger_timer = QTimer(self)
        self.trigger_timer.timeout.connect(self.check_events)
        self.trigger_timer.start(60000)  # 每分钟检查

    def _load_data(self):
        """加载数据"""
        # 添加默认事件
        for event_id, config in self.DEFAULT_EVENTS.items():
            if event_id not in self.events:
                self.events[event_id] = RandomEvent(
                    event_id=event_id,
                    **config
                )

        # 加载历史
        if self.data_path.exists():
            try:
                with open(self.data_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.event_history = data.get("history", [])
                    self.last_trigger_time = data.get("last_trigger_time", 0)
            except Exception as e:
                print(f"[RandomEvent] 加载数据失败: {e}")

    def _save_data(self):
        """保存数据（原子写入）"""
        try:
            self.data_path.parent.mkdir(parents=True, exist_ok=True)
            data = {
                "history": self.event_history[-100:],  # 只保留最近100条
                "last_trigger_time": self.last_trigger_time,
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            }
            tmp_path = str(self.data_path) + ".tmp"
            with open(tmp_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            os.replace(tmp_path, str(self.data_path))
        except Exception as e:
            print(f"[RandomEvent] 保存数据失败: {e}")
            # 清理可能残留的临时文件
            try:
                tmp_path = str(self.data_path) + ".tmp"
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
            except Exception:
                pass

    def update_stats(self, **kwargs):
        """更新统计数据"""
        self.stats.update(kwargs)

    def check_events(self):
        """检查并触发事件"""
        current_time = time.time()

        # 检查间隔
        if current_time - self.last_trigger_time < self.min_interval:
            return None

        # 随机选择事件
        possible_events = []
        for event_id, event in self.events.items():
            if event.can_trigger(self.stats) and event.should_trigger():
                possible_events.append(event)

        if not possible_events:
            return None

        # 选择一个事件
        event = random.choice(possible_events)

        # 触发事件
        return self.trigger_event(event.id)

    def trigger_event(self, event_id):
        """触发指定事件"""
        if event_id not in self.events:
            return None

        event = self.events[event_id]

        # 记录历史
        self.event_history.append({
            "id": event_id,
            "name": event.name,
            "time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "category": event.category,
        })

        # 更新触发时间
        self.last_trigger_time = time.time()

        # 保存数据
        self._save_data()

        # 发送信号
        event_data = {
            "id": event.id,
            "name": event.name,
            "description": event.description,
            "icon": event.icon,
            "category": event.category,
            "effects": event.effects,
        }
        self.event_triggered.emit(event_data)

        return event_data

    def get_event(self, event_id):
        """获取事件信息"""
        if event_id in self.events:
            event = self.events[event_id]
            return {
                "id": event.id,
                "name": event.name,
                "description": event.description,
                "probability": event.probability,
                "conditions": event.conditions,
                "effects": event.effects,
                "icon": event.icon,
                "category": event.category,
            }
        return None

    def get_all_events(self):
        """获取所有事件"""
        return {eid: self.get_event(eid) for eid in self.events}

    def get_events_by_category(self, category):
        """按分类获取事件"""
        return {eid: self.get_event(eid) for eid, e in self.events.items()
                if e.category == category}

    def get_event_history(self, limit=20):
        """获取事件历史"""
        return self.event_history[-limit:]

    def get_status(self):
        """获取系统状态"""
        return {
            "total_events": len(self.events),
            "history_count": len(self.event_history),
            "last_trigger": time.strftime("%Y-%m-%d %H:%M:%S",
                                         time.localtime(self.last_trigger_time)),
        }

    def add_event(self, event_id, name, description, probability=0.1,
                 conditions=None, effects=None, icon="✨", category="neutral"):
        """添加自定义事件"""
        self.events[event_id] = RandomEvent(
            event_id=event_id,
            name=name,
            description=description,
            probability=probability,
            conditions=conditions,
            effects=effects,
            icon=icon,
            category=category,
        )
        return True


# 测试代码
if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QLabel, QPushButton

    app = QApplication(sys.argv)

    # 创建主窗口
    window = QMainWindow()
    window.setWindowTitle("随机事件测试")
    window.setGeometry(100, 100, 400, 400)

    # 创建中心部件
    central = QWidget()
    layout = QVBoxLayout(central)

    # 创建随机事件系统
    event_system = RandomEventSystem()

    # 更新统计数据
    event_system.update_stats(
        happiness=80,
        energy=100,
        hunger=50,
        affection=70,
        level=10
    )

    # 状态显示
    status_label = QLabel("随机事件系统")
    layout.addWidget(status_label)

    # 事件显示
    event_label = QLabel("等待事件...")
    event_label.setWordWrap(True)
    layout.addWidget(event_label)

    # 更新显示
    def update_display():
        status = event_system.get_status()
        status_label.setText(f"事件总数: {status['total_events']} | 历史: {status['history_count']}")

    update_display()

    # 手动触发按钮
    def trigger_random():
        event_data = event_system.check_events()
        if event_data:
            event_label.setText(f"{event_data['icon']} {event_data['name']}\n{event_data['description']}")
        else:
            event_label.setText("没有事件触发")
        update_display()

    trigger_btn = QPushButton("触发随机事件")
    trigger_btn.clicked.connect(trigger_random)
    layout.addWidget(trigger_btn)

    # 连接信号
    event_system.event_triggered.connect(
        lambda data: print(f"事件触发: {data['name']}")
    )

    window.setCentralWidget(central)
    window.show()

    sys.exit(app.exec())
