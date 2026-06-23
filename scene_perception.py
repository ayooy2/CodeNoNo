"""
场景感知系统
检测用户活动状态、时间、应用程序等
"""

import time
from datetime import datetime
from PyQt5.QtCore import QObject, QTimer, pyqtSignal


class ScenePerception(QObject):
    """场景感知系统"""

    # 信号
    user_state_changed = pyqtSignal(str)    # 用户状态变化
    time_context_changed = pyqtSignal(str)  # 时间上下文变化
    activity_detected = pyqtSignal(str)     # 活动检测

    # 用户状态
    USER_STATES = {
        "active": "活跃",
        "idle": "空闲",
        "away": "离开",
        "busy": "忙碌",
    }

    # 时间上下文
    TIME_CONTEXTS = {
        "morning": {"name": "早上", "hours": (6, 12)},
        "afternoon": {"name": "下午", "hours": (12, 18)},
        "evening": {"name": "晚上", "hours": (18, 24)},
        "night": {"name": "深夜", "hours": (0, 6)},
    }

    def __init__(self, parent=None):
        super().__init__(parent)

        # 用户状态
        self.user_state = "active"
        self.last_activity_time = time.time()

        # 时间上下文
        self.time_context = self._get_time_context()

        # 活动计数
        self.activity_count = 0

        # 空闲阈值（秒）
        self.idle_threshold = 300  # 5分钟
        self.away_threshold = 1800  # 30分钟

        # 检查定时器
        self.check_timer = QTimer(self)
        self.check_timer.timeout.connect(self._check_state)
        self.check_timer.start(10000)  # 每10秒检查

        # 初始检查
        self._check_state()

    def _get_time_context(self):
        """获取当前时间上下文"""
        hour = datetime.now().hour

        for context_id, context_info in self.TIME_CONTEXTS.items():
            start, end = context_info["hours"]
            if start <= hour < end:
                return context_id

        return "night"

    def _check_state(self):
        """检查状态"""
        current_time = time.time()
        elapsed = current_time - self.last_activity_time

        # 检查用户状态
        new_state = "active"
        if elapsed > self.away_threshold:
            new_state = "away"
        elif elapsed > self.idle_threshold:
            new_state = "idle"

        # 状态变化
        if new_state != self.user_state:
            self.user_state = new_state
            self.user_state_changed.emit(new_state)

        # 检查时间上下文
        new_context = self._get_time_context()
        if new_context != self.time_context:
            self.time_context = new_context
            self.time_context_changed.emit(new_context)

    def report_activity(self, activity_type="general"):
        """报告用户活动"""
        self.last_activity_time = time.time()
        self.activity_count += 1

        # 如果之前是空闲/离开状态，切换到活跃
        if self.user_state in ("idle", "away"):
            self.user_state = "active"
            self.user_state_changed.emit("active")

        # 发送活动信号
        self.activity_detected.emit(activity_type)

    def get_user_state(self):
        """获取用户状态"""
        return self.user_state

    def get_user_state_name(self):
        """获取用户状态名称"""
        return self.USER_STATES.get(self.user_state, "未知")

    def get_time_context(self):
        """获取时间上下文"""
        return self.time_context

    def get_time_context_name(self):
        """获取时间上下文名称"""
        return self.TIME_CONTEXTS.get(self.time_context, {}).get("name", "未知")

    def get_idle_time(self):
        """获取空闲时间（秒）"""
        return time.time() - self.last_activity_time

    def is_user_active(self):
        """用户是否活跃"""
        return self.user_state == "active"

    def is_user_idle(self):
        """用户是否空闲"""
        return self.user_state == "idle"

    def is_user_away(self):
        """用户是否离开"""
        return self.user_state == "away"

    def is_morning(self):
        """是否是早上"""
        return self.time_context == "morning"

    def is_afternoon(self):
        """是否是下午"""
        return self.time_context == "afternoon"

    def is_evening(self):
        """是否是晚上"""
        return self.time_context == "evening"

    def is_night(self):
        """是否是深夜"""
        return self.time_context == "night"

    def get_greeting(self):
        """获取问候语"""
        hour = datetime.now().hour

        if 6 <= hour < 12:
            greetings = ["早上好！", "早安！", "新的一天开始啦！"]
        elif 12 <= hour < 14:
            greetings = ["中午好！", "该吃午饭啦！"]
        elif 14 <= hour < 18:
            greetings = ["下午好！", "下午茶时间~"]
        elif 18 <= hour < 22:
            greetings = ["晚上好！", "今天辛苦啦！"]
        else:
            greetings = ["夜深了，该休息啦！", "晚安~", "注意休息哦！"]

        import random
        return random.choice(greetings)

    def get_status_message(self):
        """获取状态消息"""
        if self.user_state == "away":
            return "你去哪里了？我好想你~"
        elif self.user_state == "idle":
            return "你在忙什么呀？"
        elif self.time_context == "night":
            return "夜深了，早点休息哦~"
        elif self.time_context == "morning":
            return "早上好！今天也要加油！"
        else:
            return None

    def get_status(self):
        """获取系统状态"""
        return {
            "user_state": self.user_state,
            "user_state_name": self.get_user_state_name(),
            "time_context": self.time_context,
            "time_context_name": self.get_time_context_name(),
            "idle_time": self.get_idle_time(),
            "activity_count": self.activity_count,
        }


# 测试代码
if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QLabel, QPushButton

    app = QApplication(sys.argv)

    # 创建主窗口
    window = QMainWindow()
    window.setWindowTitle("场景感知测试")
    window.setGeometry(100, 100, 400, 300)

    # 创建中心部件
    central = QWidget()
    layout = QVBoxLayout(central)

    # 创建场景感知系统
    perception = ScenePerception()

    # 状态显示
    state_label = QLabel("用户状态: 活跃")
    state_label.setStyleSheet("font-size: 16px; font-weight: bold;")
    layout.addWidget(state_label)

    time_label = QLabel("时间上下文: 未知")
    layout.addWidget(time_label)

    idle_label = QLabel("空闲时间: 0秒")
    layout.addWidget(idle_label)

    greeting_label = QLabel("")
    layout.addWidget(greeting_label)

    # 更新显示
    def update_display():
        status = perception.get_status()
        state_label.setText(f"用户状态: {status['user_state_name']}")
        time_label.setText(f"时间上下文: {status['time_context_name']}")
        idle_label.setText(f"空闲时间: {status['idle_time']:.0f}秒")
        greeting_label.setText(perception.get_greeting())

    update_display()

    # 报告活动按钮
    def report_activity():
        perception.report_activity("test")
        update_display()

    activity_btn = QPushButton("报告活动")
    activity_btn.clicked.connect(report_activity)
    layout.addWidget(activity_btn)

    # 定时更新
    update_timer = QTimer()
    update_timer.timeout.connect(update_display)
    update_timer.start(1000)

    # 连接信号
    perception.user_state_changed.connect(
        lambda state: print(f"用户状态变化: {state}")
    )
    perception.time_context_changed.connect(
        lambda ctx: print(f"时间上下文变化: {ctx}")
    )

    window.setCentralWidget(central)
    window.show()

    sys.exit(app.exec())
