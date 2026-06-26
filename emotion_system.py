"""
情绪系统模块
管理桌宠的情绪状态，包括情绪值追踪、状态转换、衰减机制
"""

import json
import os
import time
from pathlib import Path
from PyQt5.QtCore import QObject, QTimer, pyqtSignal


class EmotionState(QObject):
    """情绪状态管理"""

    # 情绪变化信号
    emotion_changed = pyqtSignal(str, dict)  # (状态名, 情绪值字典)
    state_changed = pyqtSignal(str)           # 状态变化信号

    # 情绪维度定义
    DIMENSIONS = {
        "happiness": {"min": 0, "max": 100, "default": 50, "decay": -0.1},  # 快乐值
        "energy":    {"min": 0, "max": 100, "default": 100, "decay": -0.5}, # 精力值
        "hunger":    {"min": 0, "max": 100, "default": 50, "decay": -0.3},  # 饱食度
        "affection": {"min": 0, "max": 100, "default": 50, "decay": -0.05}, # 亲密度
    }

    # 情绪状态定义
    STATES = {
        "happy":   {"happiness": (70, 100), "energy": (50, 100)},
        "sad":     {"happiness": (0, 30), "energy": (0, 50)},
        "angry":   {"happiness": (0, 40), "energy": (60, 100)},
        "tired":   {"energy": (0, 30)},
        "hungry":  {"hunger": (0, 30)},
        "loving":  {"affection": (80, 100)},
        "neutral": {},
    }

    # 互动对情绪的影响
    INTERACTION_EFFECTS = {
        "pet":     {"happiness": +10, "affection": +5, "energy": -2},
        "feed":    {"hunger": +30, "happiness": +5, "energy": +5},
        "play":    {"happiness": +15, "energy": -20, "affection": +10, "hunger": -8},
        "talk":    {"happiness": +5, "affection": +10, "energy": -3},
        "sleep":   {"energy": +50, "hunger": -10, "happiness": +5},
        "ignore":  {"happiness": -5, "affection": -3},
        "wave":    {"happiness": +8, "affection": +5},
        "click":   {"happiness": +5, "affection": +3},
    }

    def __init__(self, data_path=None, parent=None):
        super().__init__(parent)

        # 数据存储路径
        if data_path:
            self.data_path = Path(data_path)
        else:
            self.data_path = Path(__file__).parent / "data" / "emotion.json"

        # 初始化情绪值
        self.values = {}
        for dim, config in self.DIMENSIONS.items():
            self.values[dim] = config["default"]

        # 当前状态
        self.current_state = "neutral"

        # 上次更新时间
        self.last_update = time.time()

        # 加载保存的数据
        self.load()

        # 衰减定时器（每分钟更新一次）
        self.decay_timer = QTimer(self)
        self.decay_timer.timeout.connect(self.update_decay)
        self.decay_timer.start(60000)  # 60秒

    def get_value(self, dimension):
        """获取指定维度的情绪值"""
        return self.values.get(dimension, 0)

    def get_all_values(self):
        """获取所有情绪值"""
        return self.values.copy()

    def set_value(self, dimension, value):
        """设置指定维度的情绪值"""
        if dimension not in self.DIMENSIONS:
            return False

        config = self.DIMENSIONS[dimension]
        self.values[dimension] = max(config["min"], min(config["max"], value))

        # 更新状态
        self._update_state()

        # 发送信号
        self.emotion_changed.emit(self.current_state, self.get_all_values())

        return True

    def apply_interaction(self, interaction_type):
        """应用互动效果"""
        if interaction_type not in self.INTERACTION_EFFECTS:
            return False

        effects = self.INTERACTION_EFFECTS[interaction_type]

        for dim, delta in effects.items():
            if dim in self.values:
                config = self.DIMENSIONS[dim]
                self.values[dim] = max(config["min"], min(config["max"], self.values[dim] + delta))

        # 更新状态
        self._update_state()

        # 发送信号
        self.emotion_changed.emit(self.current_state, self.get_all_values())

        # 保存数据
        self.save()

        return True

    def update_decay(self):
        """更新情绪衰减"""
        now = time.time()
        elapsed_minutes = (now - self.last_update) / 60.0

        if elapsed_minutes < 1:
            return

        # 应用衰减
        for dim, config in self.DIMENSIONS.items():
            decay = config["decay"] * elapsed_minutes
            self.values[dim] = max(config["min"], min(config["max"], self.values[dim] + decay))

        # 更新时间戳
        self.last_update = now

        # 更新状态
        self._update_state()

        # 发送信号
        self.emotion_changed.emit(self.current_state, self.get_all_values())

        # 保存数据
        self.save()

    def _update_state(self):
        """根据情绪值更新状态"""
        new_state = "neutral"

        # 按优先级检查状态
        for state_name, conditions in self.STATES.items():
            if state_name == "neutral":
                continue

            match = True
            for dim, (min_val, max_val) in conditions.items():
                if dim in self.values:
                    if not (min_val <= self.values[dim] <= max_val):
                        match = False
                        break

            if match:
                new_state = state_name
                break

        # 状态变化时发送信号
        if new_state != self.current_state:
            self.current_state = new_state
            self.state_changed.emit(new_state)

    def get_state(self):
        """获取当前情绪状态"""
        return self.current_state

    def get_state_description(self):
        """获取当前状态描述"""
        descriptions = {
            "happy": "开心",
            "sad": "伤心",
            "angry": "生气",
            "tired": "疲惫",
            "hungry": "饥饿",
            "loving": "亲昵",
            "neutral": "平静",
        }
        return descriptions.get(self.current_state, "未知")

    def get_mood_score(self):
        """获取综合心情分数（0-100）"""
        weights = {
            "happiness": 0.4,
            "energy": 0.2,
            "hunger": 0.2,
            "affection": 0.2,
        }
        score = 0
        for dim, weight in weights.items():
            score += self.values.get(dim, 0) * weight
        return min(100, max(0, score))

    def save(self):
        """保存情绪数据（原子写入，防止数据丢失）"""
        tmp_path = str(self.data_path) + '.tmp'
        try:
            self.data_path.parent.mkdir(parents=True, exist_ok=True)
            data = {
                "values": self.values,
                "state": self.current_state,
                "last_update": self.last_update,
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            }
            with open(tmp_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            os.replace(tmp_path, self.data_path)
        except Exception as e:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
            print(f"[Emotion] 保存失败: {e}")

    def load(self):
        """加载情绪数据"""
        if not self.data_path.exists():
            return False

        try:
            with open(self.data_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # 恢复情绪值（带范围验证）
            if "values" in data:
                for dim, value in data["values"].items():
                    if dim in self.DIMENSIONS:
                        config = self.DIMENSIONS[dim]
                        # 钳制值到有效范围
                        self.values[dim] = max(config["min"], min(config["max"], float(value)))

            # 恢复时间戳（限制衰减量，避免长时间未运行导致的剧烈变化）
            if "last_update" in data:
                last_update = data["last_update"]
                # 如果上次更新超过1小时，限制为1小时前（避免大量衰减）
                max_gap = 3600  # 1小时
                if time.time() - last_update > max_gap:
                    self.last_update = time.time() - max_gap
                else:
                    self.last_update = last_update

            # 更新状态
            self._update_state()

            return True
        except Exception as e:
            print(f"[Emotion] 加载失败: {e}")
            return False

    def reset(self):
        """重置情绪值"""
        for dim, config in self.DIMENSIONS.items():
            self.values[dim] = config["default"]

        self.current_state = "neutral"
        self.last_update = time.time()

        self.save()
        self.emotion_changed.emit(self.current_state, self.get_all_values())
        self.state_changed.emit(self.current_state)

    def get_debug_info(self):
        """获取调试信息"""
        return {
            "values": self.values,
            "state": self.current_state,
            "mood_score": self.get_mood_score(),
            "last_update": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(self.last_update)),
        }


# 测试代码
if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QLabel, QPushButton, QHBoxLayout

    app = QApplication(sys.argv)

    # 创建主窗口
    window = QMainWindow()
    window.setWindowTitle("情绪系统测试")
    window.setGeometry(100, 100, 400, 500)

    # 创建中心部件
    central = QWidget()
    layout = QVBoxLayout(central)

    # 创建情绪系统
    emotion = EmotionState()

    # 状态显示
    state_label = QLabel(f"当前状态: {emotion.get_state_description()}")
    state_label.setStyleSheet("font-size: 18px; font-weight: bold;")
    layout.addWidget(state_label)

    # 情绪值显示
    value_labels = {}
    for dim in EmotionState.DIMENSIONS:
        label = QLabel(f"{dim}: {emotion.get_value(dim):.1f}")
        layout.addWidget(label)
        value_labels[dim] = label

    # 心情分数
    mood_label = QLabel(f"心情分数: {emotion.get_mood_score():.1f}")
    layout.addWidget(mood_label)

    # 更新显示函数
    def update_display():
        state_label.setText(f"当前状态: {emotion.get_state_description()}")
        for dim, label in value_labels.items():
            label.setText(f"{dim}: {emotion.get_value(dim):.1f}")
        mood_label.setText(f"心情分数: {emotion.get_mood_score():.1f}")

    # 连接信号
    emotion.emotion_changed.connect(lambda: update_display())

    # 互动按钮
    btn_layout = QHBoxLayout()

    for action in ["pet", "feed", "play", "talk", "sleep"]:
        btn = QPushButton(action)
        btn.clicked.connect(lambda checked, a=action: emotion.apply_interaction(a))
        btn_layout.addWidget(btn)

    layout.addLayout(btn_layout)

    # 重置按钮
    reset_btn = QPushButton("重置")
    reset_btn.clicked.connect(lambda: emotion.reset())
    layout.addWidget(reset_btn)

    window.setCentralWidget(central)
    window.show()

    sys.exit(app.exec())
