"""
节日活动系统
检测节日、提供特殊动画、台词和奖励
"""

import json
import os
import time
from datetime import datetime, date
from pathlib import Path
from PyQt5.QtCore import QObject, QTimer, pyqtSignal


class Festival:
    """节日类"""

    def __init__(self, festival_id, name, date_str, duration_days=1,
                 messages=None, animations=None, rewards=None,
                 icon="🎉", lunar=False):
        self.id = festival_id
        self.name = name
        self.date_str = date_str
        self.duration_days = duration_days
        self.messages = messages or []
        self.animations = animations or []
        self.rewards = rewards or {}
        self.icon = icon
        self.lunar = lunar

    def is_active(self, check_date=None):
        """检查节日是否在活动期间"""
        if check_date is None:
            check_date = date.today()

        try:
            # 解析节日日期
            festival_date = datetime.strptime(self.date_str, "%m-%d").date()
            festival_date = festival_date.replace(year=check_date.year)

            # 计算活动期间
            from datetime import timedelta
            start_date = festival_date
            end_date = festival_date + timedelta(days=self.duration_days - 1)

            return start_date <= check_date <= end_date
        except Exception:
            return False

    def get_message(self):
        """获取随机节日消息"""
        if self.messages:
            import random
            return random.choice(self.messages)
        return f"{self.icon} {self.name}快乐！"

    def get_animation(self):
        """获取随机节日动画"""
        if self.animations:
            import random
            return random.choice(self.animations)
        return "happy"


class FestivalSystem(QObject):
    """节日活动系统"""

    # 信号
    festival_detected = pyqtSignal(dict)  # 检测到节日
    festival_reward = pyqtSignal(dict)     # 节日奖励

    # 默认节日定义
    DEFAULT_FESTIVALS = {
        # 中国节日
        "spring_festival": {
            "name": "春节",
            "date_str": "01-01",  # 简化处理，实际应该是农历
            "duration_days": 7,
            "messages": [
                "🧧 新年快乐！恭喜发财！",
                "🎆 祝你新年万事如意！",
                "🎊 新年新气象！",
            ],
            "animations": ["happy", "wave"],
            "rewards": {"coins": 100, "exp": 50},
            "icon": "🧧",
        },
        "mid_autumn": {
            "name": "中秋节",
            "date_str": "09-15",  # 简化处理
            "duration_days": 1,
            "messages": [
                "🌕 中秋快乐！月圆人团圆！",
                "🥮 吃月饼啦！",
                "🌙 但愿人长久，千里共婵娟！",
            ],
            "animations": ["happy"],
            "rewards": {"coins": 50, "exp": 30},
            "icon": "🌕",
        },
        "dragon_boat": {
            "name": "端午节",
            "date_str": "06-05",  # 简化处理
            "duration_days": 1,
            "messages": [
                "🐲 端午节快乐！",
                "🥟 吃粽子啦！",
                "🐉 龙舟竞渡！",
            ],
            "animations": ["play"],
            "rewards": {"coins": 50, "exp": 30},
            "icon": "🐲",
        },

        # 西方节日
        "christmas": {
            "name": "圣诞节",
            "date_str": "12-25",
            "duration_days": 3,
            "messages": [
                "🎄 Merry Christmas！",
                "🎅 圣诞快乐！",
                "🎁 礼物来啦！",
            ],
            "animations": ["happy", "wave"],
            "rewards": {"coins": 80, "exp": 40},
            "icon": "🎄",
        },
        "halloween": {
            "name": "万圣节",
            "date_str": "10-31",
            "duration_days": 1,
            "messages": [
                "🎃 Trick or Treat！",
                "👻 万圣节快乐！",
                "🦇 不给糖就捣蛋！",
            ],
            "animations": ["play"],
            "rewards": {"coins": 60, "exp": 30},
            "icon": "🎃",
        },
        "valentines": {
            "name": "情人节",
            "date_str": "02-14",
            "duration_days": 1,
            "messages": [
                "❤️ 情人节快乐！",
                "💕 爱你哦！",
                "💖 Happy Valentine's Day！",
            ],
            "animations": ["happy"],
            "rewards": {"coins": 50, "exp": 30},
            "icon": "❤️",
        },
        "new_year": {
            "name": "元旦",
            "date_str": "01-01",
            "duration_days": 1,
            "messages": [
                "🎊 元旦快乐！",
                "🎉 新年新气象！",
                "✨ 祝你新的一年万事如意！",
            ],
            "animations": ["happy", "wave"],
            "rewards": {"coins": 80, "exp": 40},
            "icon": "🎊",
        },

        # 网络节日
        "programmers_day": {
            "name": "程序员节",
            "date_str": "10-24",
            "duration_days": 1,
            "messages": [
                "💻 程序员节快乐！",
                "🖥️ 今天也要写没有bug的代码！",
                "⌨️ Code all day, code all night！",
            ],
            "animations": ["think"],
            "rewards": {"coins": 100, "exp": 50},
            "icon": "💻",
        },
        "cats_day": {
            "name": "国际猫咪日",
            "date_str": "08-08",
            "duration_days": 1,
            "messages": [
                "🐱 国际猫咪日快乐！",
                "😺 喵~今天是我的节日！",
                "🐾 猫咪最可爱！",
            ],
            "animations": ["happy", "wave", "play"],
            "rewards": {"coins": 80, "exp": 40},
            "icon": "🐱",
        },
    }

    def __init__(self, data_path=None, parent=None):
        super().__init__(parent)

        # 数据路径
        if data_path:
            self.data_path = Path(data_path)
        else:
            self.data_path = Path(__file__).parent / "data" / "festivals.json"

        # 节日字典
        self.festivals = {}

        # 当前活动节日
        self.active_festivals = []

        # 已领取的奖励
        self.claimed_rewards = set()

        # 加载数据
        self._load_data()

        # 检查定时器（每天检查一次）
        self.check_timer = QTimer(self)
        self.check_timer.timeout.connect(self.check_festivals)
        self.check_timer.start(3600000)  # 1小时

        # 初始检查
        self.check_festivals()

    def _load_data(self):
        """加载数据"""
        # 添加默认节日
        for festival_id, config in self.DEFAULT_FESTIVALS.items():
            if festival_id not in self.festivals:
                self.festivals[festival_id] = Festival(
                    festival_id=festival_id,
                    **config
                )

        # 加载已领取的奖励
        if self.data_path.exists():
            try:
                with open(self.data_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    raw_rewards = data.get("claimed_rewards") or []
                    self.claimed_rewards = set(raw_rewards)
            except Exception as e:
                print(f"[Festival] 加载数据失败: {e}")

    def _save_data(self):
        """保存数据（原子写入）"""
        try:
            self.data_path.parent.mkdir(parents=True, exist_ok=True)
            data = {
                "claimed_rewards": list(self.claimed_rewards),
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            }
            tmp_path = str(self.data_path) + ".tmp"
            with open(tmp_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            os.replace(tmp_path, str(self.data_path))
        except Exception as e:
            print(f"[Festival] 保存数据失败: {e}")
            # 清理可能残留的临时文件
            try:
                tmp_path = str(self.data_path) + ".tmp"
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
            except Exception:
                pass

    def check_festivals(self):
        """检查当前节日"""
        self.active_festivals = []
        today = date.today()

        for festival_id, festival in self.festivals.items():
            if festival.is_active(today):
                self.active_festivals.append(festival_id)

                # 检查是否需要发放奖励
                reward_key = f"{festival_id}_{today.year}"
                if reward_key not in self.claimed_rewards:
                    self.festival_detected.emit({
                        "id": festival_id,
                        "name": festival.name,
                        "icon": festival.icon,
                        "message": festival.get_message(),
                        "rewards": festival.rewards,
                    })

        return self.active_festivals

    def get_active_festivals(self):
        """获取当前活动节日"""
        return self.active_festivals

    def get_festival_info(self, festival_id):
        """获取节日信息"""
        if festival_id in self.festivals:
            festival = self.festivals[festival_id]
            return {
                "id": festival.id,
                "name": festival.name,
                "date": festival.date_str,
                "duration": festival.duration_days,
                "icon": festival.icon,
                "messages": festival.messages,
                "animations": festival.animations,
                "rewards": festival.rewards,
                "is_active": festival.is_active(),
            }
        return None

    def get_all_festivals(self):
        """获取所有节日"""
        return {fid: self.get_festival_info(fid) for fid in self.festivals}

    def get_festival_message(self, festival_id=None):
        """获取节日消息"""
        if festival_id:
            if festival_id in self.festivals:
                return self.festivals[festival_id].get_message()
        else:
            # 返回当前活动节日的消息
            if self.active_festivals:
                import random
                festival_id = random.choice(self.active_festivals)
                return self.festivals[festival_id].get_message()
        return None

    def get_festival_animation(self, festival_id=None):
        """获取节日动画"""
        if festival_id:
            if festival_id in self.festivals:
                return self.festivals[festival_id].get_animation()
        else:
            # 返回当前活动节日的动画
            if self.active_festivals:
                import random
                festival_id = random.choice(self.active_festivals)
                return self.festivals[festival_id].get_animation()
        return None

    def claim_reward(self, festival_id):
        """领取节日奖励"""
        today = date.today()
        reward_key = f"{festival_id}_{today.year}"

        if reward_key in self.claimed_rewards:
            return None

        if festival_id not in self.festivals:
            return None

        festival = self.festivals[festival_id]

        if not festival.is_active():
            return None

        # 标记已领取
        self.claimed_rewards.add(reward_key)
        self._save_data()

        # 发送奖励信号
        self.festival_reward.emit({
            "festival_id": festival_id,
            "rewards": festival.rewards,
        })

        return festival.rewards

    def is_reward_claimed(self, festival_id):
        """检查奖励是否已领取"""
        today = date.today()
        reward_key = f"{festival_id}_{today.year}"
        return reward_key in self.claimed_rewards

    def add_festival(self, festival_id, name, date_str, duration_days=1,
                    messages=None, animations=None, rewards=None, icon="🎉"):
        """添加自定义节日"""
        self.festivals[festival_id] = Festival(
            festival_id=festival_id,
            name=name,
            date_str=date_str,
            duration_days=duration_days,
            messages=messages,
            animations=animations,
            rewards=rewards,
            icon=icon,
        )
        return True

    def get_status(self):
        """获取系统状态"""
        return {
            "total_festivals": len(self.festivals),
            "active_festivals": len(self.active_festivals),
            "claimed_rewards": len(self.claimed_rewards),
        }


# 测试代码
if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QLabel, QPushButton

    app = QApplication(sys.argv)

    # 创建主窗口
    window = QMainWindow()
    window.setWindowTitle("节日系统测试")
    window.setGeometry(100, 100, 400, 400)

    # 创建中心部件
    central = QWidget()
    layout = QVBoxLayout(central)

    # 创建节日系统
    festival_system = FestivalSystem()

    # 状态显示
    status_label = QLabel("节日系统状态")
    layout.addWidget(status_label)

    # 当前节日显示
    festival_label = QLabel("当前活动节日: 无")
    layout.addWidget(festival_label)

    # 更新显示
    def update_display():
        status = festival_system.get_status()
        status_label.setText(f"节日总数: {status['total_festivals']} | 活动中: {status['active_festivals']}")

        active = festival_system.get_active_festivals()
        if active:
            names = [festival_system.get_festival_info(fid)["name"] for fid in active]
            festival_label.setText(f"当前活动节日: {', '.join(names)}")
        else:
            festival_label.setText("当前活动节日: 无")

    update_display()

    # 检查按钮
    check_btn = QPushButton("检查节日")
    check_btn.clicked.connect(update_display)
    layout.addWidget(check_btn)

    # 领取奖励按钮
    def claim_reward():
        active = festival_system.get_active_festivals()
        if active:
            for fid in active:
                rewards = festival_system.claim_reward(fid)
                if rewards:
                    festival_label.setText(f"领取奖励: {rewards}")
                    break
        else:
            festival_label.setText("没有活动节日")

    claim_btn = QPushButton("领取奖励")
    claim_btn.clicked.connect(claim_reward)
    layout.addWidget(claim_btn)

    # 连接信号
    festival_system.festival_detected.connect(
        lambda data: print(f"检测到节日: {data['name']}")
    )
    festival_system.festival_reward.connect(
        lambda data: print(f"获得奖励: {data['rewards']}")
    )

    window.setCentralWidget(central)
    window.show()

    sys.exit(app.exec())
