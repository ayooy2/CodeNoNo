"""
提醒系统模块
管理各种定时提醒，如喝水、休息、眼睛休息等
"""

import json
import os
import time
from pathlib import Path
from datetime import datetime, timedelta
from PyQt5.QtCore import QObject, QTimer, pyqtSignal


class Reminder:
    """提醒项"""

    def __init__(self, reminder_id, name, message, icon="⏰",
                 interval_minutes=30, enabled=True, sound=True):
        self.id = reminder_id
        self.name = name
        self.message = message
        self.icon = icon
        self.interval_minutes = interval_minutes
        self.enabled = enabled
        self.sound = sound

        # 状态
        self.last_triggered = None
        self.next_trigger = None
        self.trigger_count = 0

        # 计算下次触发时间
        self._calculate_next_trigger()

    def _calculate_next_trigger(self):
        """计算下次触发时间"""
        if self.last_triggered:
            self.next_trigger = self.last_triggered + timedelta(minutes=self.interval_minutes)
        else:
            self.next_trigger = datetime.now() + timedelta(minutes=self.interval_minutes)

    def should_trigger(self):
        """检查是否应该触发"""
        if not self.enabled:
            return False
        return datetime.now() >= self.next_trigger

    def trigger(self):
        """触发提醒"""
        self.last_triggered = datetime.now()
        self.trigger_count += 1
        self._calculate_next_trigger()
        return {
            "id": self.id,
            "name": self.name,
            "message": self.message,
            "icon": self.icon,
            "sound": self.sound,
        }

    def reset(self):
        """重置提醒"""
        self.last_triggered = None
        self.trigger_count = 0
        self._calculate_next_trigger()

    def to_dict(self):
        """转换为字典"""
        return {
            "id": self.id,
            "name": self.name,
            "message": self.message,
            "icon": self.icon,
            "interval_minutes": self.interval_minutes,
            "enabled": self.enabled,
            "sound": self.sound,
            "last_triggered": self.last_triggered.isoformat() if self.last_triggered else None,
            "trigger_count": self.trigger_count,
        }

    @classmethod
    def from_dict(cls, data):
        """从字典创建"""
        if not isinstance(data, dict):
            raise ValueError(f"提醒数据必须是字典，实际类型: {type(data)}")
        # 必填字段校验
        for field in ("id", "name", "message"):
            if field not in data:
                raise ValueError(f"提醒数据缺少必填字段: {field}")
        reminder = cls(
            reminder_id=data["id"],
            name=data["name"],
            message=data["message"],
            icon=data.get("icon", "⏰"),
            interval_minutes=data.get("interval_minutes", 30),
            enabled=data.get("enabled", True),
            sound=data.get("sound", True),
        )
        if data.get("last_triggered"):
            reminder.last_triggered = datetime.fromisoformat(data["last_triggered"])
            reminder._calculate_next_trigger()
        reminder.trigger_count = data.get("trigger_count", 0)
        return reminder


class ReminderSystem(QObject):
    """提醒系统"""

    # 信号
    reminder_triggered = pyqtSignal(dict)  # 提醒触发信号
    reminder_added = pyqtSignal(str)        # 添加提醒信号
    reminder_removed = pyqtSignal(str)      # 移除提醒信号

    # 默认提醒
    DEFAULT_REMINDERS = {
        "drink_water": {
            "name": "喝水提醒",
            "message": "记得喝水哦！保持水分很重要~",
            "icon": "💧",
            "interval_minutes": 30,
            "enabled": True,
            "sound": True,
        },
        "eye_rest": {
            "name": "眼睛休息",
            "message": "看看远处，让眼睛休息一下！",
            "icon": "👀",
            "interval_minutes": 45,
            "enabled": True,
            "sound": True,
        },
        "stretch": {
            "name": "伸展运动",
            "message": "站起来活动一下吧！",
            "icon": "🧘",
            "interval_minutes": 60,
            "enabled": True,
            "sound": True,
        },
        "posture": {
            "name": "坐姿提醒",
            "message": "注意坐姿哦！",
            "icon": "💺",
            "interval_minutes": 45,
            "enabled": True,
            "sound": True,
        },
        "break_reminder": {
            "name": "休息提醒",
            "message": "工作了一段时间，休息一下吧！",
            "icon": "☕",
            "interval_minutes": 90,
            "enabled": True,
            "sound": True,
        },
    }

    def __init__(self, data_path=None, parent=None):
        super().__init__(parent)

        # 数据路径
        if data_path:
            self.data_path = Path(data_path)
        else:
            self.data_path = Path(__file__).parent / "data" / "reminders.json"

        # 提醒字典
        self.reminders = {}

        # 加载提醒
        self._load_reminders()

        # 检查定时器（每分钟检查一次）
        self.check_timer = QTimer(self)
        self.check_timer.timeout.connect(self._check_reminders)
        self.check_timer.start(60000)  # 60秒

        # 初始检查
        self._check_reminders()

    def _load_reminders(self):
        """加载提醒"""
        if self.data_path.exists():
            try:
                with open(self.data_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for reminder_id, reminder_data in data.items():
                        self.reminders[reminder_id] = Reminder.from_dict(reminder_data)
            except Exception as e:
                print(f"[Reminder] 加载提醒失败: {e}")

        # 添加默认提醒（如果不存在）
        for reminder_id, config in self.DEFAULT_REMINDERS.items():
            if reminder_id not in self.reminders:
                self.reminders[reminder_id] = Reminder(
                    reminder_id=reminder_id,
                    **config
                )

    def _save_reminders(self):
        """保存提醒（原子写入，防止数据丢失）"""
        tmp_path = str(self.data_path) + '.tmp'
        try:
            self.data_path.parent.mkdir(parents=True, exist_ok=True)
            data = {}
            for reminder_id, reminder in self.reminders.items():
                data[reminder_id] = reminder.to_dict()
            with open(tmp_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            os.replace(tmp_path, self.data_path)
        except Exception as e:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
            print(f"[Reminder] 保存提醒失败: {e}")

    def _check_reminders(self):
        """检查并触发提醒"""
        has_triggered = False
        for reminder_id, reminder in self.reminders.items():
            if reminder.should_trigger():
                trigger_data = reminder.trigger()
                self.reminder_triggered.emit(trigger_data)
                has_triggered = True
        # 循环外统一保存一次
        if has_triggered:
            self._save_reminders()

    def add_reminder(self, reminder_id, name, message, icon="⏰",
                     interval_minutes=30, enabled=True, sound=True):
        """添加提醒"""
        if reminder_id in self.reminders:
            return False

        self.reminders[reminder_id] = Reminder(
            reminder_id=reminder_id,
            name=name,
            message=message,
            icon=icon,
            interval_minutes=interval_minutes,
            enabled=enabled,
            sound=sound,
        )

        self._save_reminders()
        self.reminder_added.emit(reminder_id)
        return True

    def remove_reminder(self, reminder_id):
        """移除提醒"""
        if reminder_id not in self.reminders:
            return False

        del self.reminders[reminder_id]
        self._save_reminders()
        self.reminder_removed.emit(reminder_id)
        return True

    def enable_reminder(self, reminder_id):
        """启用提醒"""
        if reminder_id in self.reminders:
            self.reminders[reminder_id].enabled = True
            self._save_reminders()
            return True
        return False

    def disable_reminder(self, reminder_id):
        """禁用提醒"""
        if reminder_id in self.reminders:
            self.reminders[reminder_id].enabled = False
            self._save_reminders()
            return True
        return False

    def update_reminder(self, reminder_id, **kwargs):
        """更新提醒"""
        if reminder_id not in self.reminders:
            return False

        reminder = self.reminders[reminder_id]

        for key, value in kwargs.items():
            if hasattr(reminder, key):
                setattr(reminder, key, value)

        # 重新计算触发时间
        reminder._calculate_next_trigger()

        self._save_reminders()
        return True

    def get_reminder(self, reminder_id):
        """获取提醒"""
        return self.reminders.get(reminder_id)

    def get_all_reminders(self):
        """获取所有提醒"""
        return {rid: r.to_dict() for rid, r in self.reminders.items()}

    def get_enabled_reminders(self):
        """获取启用的提醒"""
        return {rid: r.to_dict() for rid, r in self.reminders.items() if r.enabled}

    def reset_reminder(self, reminder_id):
        """重置提醒"""
        if reminder_id in self.reminders:
            self.reminders[reminder_id].reset()
            self._save_reminders()
            return True
        return False

    def reset_all_reminders(self):
        """重置所有提醒"""
        for reminder in self.reminders.values():
            reminder.reset()
        self._save_reminders()

    def trigger_reminder_now(self, reminder_id):
        """立即触发提醒"""
        if reminder_id in self.reminders:
            trigger_data = self.reminders[reminder_id].trigger()
            self.reminder_triggered.emit(trigger_data)
            self._save_reminders()
            return trigger_data
        return None

    def get_status(self):
        """获取系统状态"""
        enabled_count = sum(1 for r in self.reminders.values() if r.enabled)
        total_count = len(self.reminders)

        return {
            "total_reminders": total_count,
            "enabled_reminders": enabled_count,
            "reminders": self.get_all_reminders(),
        }


# 测试代码
if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QLabel, QPushButton, QCheckBox

    app = QApplication(sys.argv)

    # 创建主窗口
    window = QMainWindow()
    window.setWindowTitle("提醒系统测试")
    window.setGeometry(100, 100, 400, 500)

    # 创建中心部件
    central = QWidget()
    layout = QVBoxLayout(central)

    # 创建提醒系统
    reminder_system = ReminderSystem()

    # 状态显示
    status_label = QLabel("提醒系统状态")
    layout.addWidget(status_label)

    # 提醒列表
    reminder_labels = {}
    for reminder_id, reminder in reminder_system.get_all_reminders().items():
        checkbox = QCheckBox(f"{reminder['icon']} {reminder['name']} ({reminder['interval_minutes']}分钟)")
        checkbox.setChecked(reminder['enabled'])
        checkbox.stateChanged.connect(lambda state, rid=reminder_id: (
            reminder_system.enable_reminder(rid) if state else reminder_system.disable_reminder(rid)
        ))
        layout.addWidget(checkbox)
        reminder_labels[reminder_id] = checkbox

    # 手动触发按钮
    def trigger_drink():
        data = reminder_system.trigger_reminder_now("drink_water")
        if data:
            status_label.setText(f"触发: {data['message']}")

    trigger_btn = QPushButton("手动触发喝水提醒")
    trigger_btn.clicked.connect(trigger_drink)
    layout.addWidget(trigger_btn)

    # 更新状态
    def update_status():
        status = reminder_system.get_status()
        status_label.setText(f"提醒系统: {status['enabled_reminders']}/{status['total_reminders']} 启用")

    update_status()

    # 连接信号
    reminder_system.reminder_triggered.connect(lambda data: status_label.setText(f"触发: {data['message']}"))

    window.setCentralWidget(central)
    window.show()

    sys.exit(app.exec())
