"""
状态面板模块
显示桌宠的情绪状态、成长等级、统计数据等信息
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QProgressBar, QFrame, QGroupBox, QPushButton)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QColor, QPalette


class StatusPanel(QWidget):
    """状态面板"""

    # 信号
    panel_closed = pyqtSignal()

    def __init__(self, emotion_system=None, growth_system=None,
                 skin_shop=None, achievement_system=None, parent=None):
        super().__init__(parent)

        self.emotion = emotion_system
        self.growth = growth_system
        self.skin_shop = skin_shop
        self.achievement_system = achievement_system

        self.setWindowTitle("NoNo状态")
        self.setFixedSize(300, 600)
        self.setWindowFlags(Qt.Dialog | Qt.WindowStaysOnTopHint | Qt.Tool)

        self.init_ui()

        # 更新定时器
        self.update_timer = QTimer(self)
        self.update_timer.timeout.connect(self.update_display)
        self.update_timer.start(1000)  # 每秒更新

        # 初始更新
        self.update_display()

    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(15, 15, 15, 15)

        # 标题
        title_label = QLabel("📊 NoNo状态")
        title_label.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: bold;
                color: #40caff;
                padding: 5px;
            }
        """)
        layout.addWidget(title_label)

        # 分隔线
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("background-color: rgba(64, 202, 255, 0.3);")
        layout.addWidget(line)

        # 情绪状态组
        emotion_group = QGroupBox("情绪状态")
        emotion_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: bold;
                color: #ecf6ff;
                border: 1px solid rgba(64, 202, 255, 0.3);
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        emotion_layout = QVBoxLayout(emotion_group)

        # 情绪状态显示
        self.state_label = QLabel("状态: 平静")
        self.state_label.setStyleSheet("font-size: 16px; color: #FF6B9D;")
        emotion_layout.addWidget(self.state_label)

        # 情绪值进度条
        self.emotion_bars = {}
        emotion_items = [
            ("happiness", "心情", "#FF6B9D"),
            ("energy", "精力", "#4ec9b0"),
            ("hunger", "饱食", "#dcdcaa"),
            ("affection", "亲密", "#c586c0"),
        ]

        for key, name, color in emotion_items:
            bar_layout = QHBoxLayout()

            name_label = QLabel(f"{name}:")
            name_label.setFixedWidth(50)
            name_label.setStyleSheet(f"color: {color};")
            bar_layout.addWidget(name_label)

            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setTextVisible(False)
            bar.setFixedHeight(12)
            bar.setStyleSheet(f"""
                QProgressBar {{
                    border: 1px solid #555;
                    border-radius: 5px;
                    background: #333;
                }}
                QProgressBar::chunk {{
                    background: {color};
                    border-radius: 5px;
                }}
            """)
            bar_layout.addWidget(bar)

            value_label = QLabel("50")
            value_label.setFixedWidth(30)
            value_label.setAlignment(Qt.AlignRight)
            value_label.setStyleSheet(f"color: {color};")
            bar_layout.addWidget(value_label)

            emotion_layout.addLayout(bar_layout)

            self.emotion_bars[key] = {
                "bar": bar,
                "value_label": value_label,
            }

        layout.addWidget(emotion_group)

        # 成长状态组
        growth_group = QGroupBox("成长状态")
        growth_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: bold;
                color: #ecf6ff;
                border: 1px solid rgba(64, 202, 255, 0.3);
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        growth_layout = QVBoxLayout(growth_group)

        # 等级和阶段
        self.level_label = QLabel("等级: Lv.1")
        self.level_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #40caff;")
        growth_layout.addWidget(self.level_label)

        self.stage_label = QLabel("阶段: 幼猫期")
        self.stage_label.setStyleSheet("font-size: 14px; color: #dcdcaa;")
        growth_layout.addWidget(self.stage_label)

        # 经验值进度条
        exp_layout = QHBoxLayout()

        exp_name_label = QLabel("经验:")
        exp_name_label.setFixedWidth(50)
        exp_name_label.setStyleSheet("color: #569cd6;")
        exp_layout.addWidget(exp_name_label)

        self.exp_bar = QProgressBar()
        self.exp_bar.setRange(0, 100)
        self.exp_bar.setTextVisible(False)
        self.exp_bar.setFixedHeight(12)
        self.exp_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid #555;
                border-radius: 5px;
                background: #333;
            }
            QProgressBar::chunk {
                background: #569cd6;
                border-radius: 5px;
            }
        """)
        exp_layout.addWidget(self.exp_bar)

        self.exp_label = QLabel("0/100")
        self.exp_label.setFixedWidth(60)
        self.exp_label.setAlignment(Qt.AlignRight)
        self.exp_label.setStyleSheet("color: #569cd6;")
        exp_layout.addWidget(self.exp_label)

        growth_layout.addLayout(exp_layout)

        # 总经验值
        self.total_exp_label = QLabel("总经验: 0")
        self.total_exp_label.setStyleSheet("font-size: 12px; color: #666;")
        growth_layout.addWidget(self.total_exp_label)

        layout.addWidget(growth_group)

        # 统计数据组
        stats_group = QGroupBox("统计数据")
        stats_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: bold;
                color: #ecf6ff;
                border: 1px solid rgba(64, 202, 255, 0.3);
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        stats_layout = QVBoxLayout(stats_group)

        self.stats_labels = {
            "interactions": QLabel("互动次数: 0"),
            "feeds": QLabel("喂食次数: 0"),
            "plays": QLabel("玩耍次数: 0"),
            "streak": QLabel("连续登录: 0天"),
        }

        for label in self.stats_labels.values():
            label.setStyleSheet("font-size: 12px; color: #d4d4d4;")
            stats_layout.addWidget(label)

        layout.addWidget(stats_group)

        # 金币和成就组
        shop_group = QGroupBox("金币与成就")
        shop_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: bold;
                color: #ecf6ff;
                border: 1px solid rgba(64, 202, 255, 0.3);
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        shop_layout = QVBoxLayout(shop_group)

        # 金币显示
        self.coins_label = QLabel("金币: 0")
        self.coins_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #dcdcaa;")
        shop_layout.addWidget(self.coins_label)

        # 心情分数
        self.mood_label = QLabel("心情分数: 50")
        self.mood_label.setStyleSheet("font-size: 12px; color: #FF6B9D;")
        shop_layout.addWidget(self.mood_label)

        # 成就进度
        self.achievement_label = QLabel("成就: 0/0")
        self.achievement_label.setStyleSheet("font-size: 12px; color: #4ec9b0;")
        shop_layout.addWidget(self.achievement_label)

        # 成就进度条
        ach_layout = QHBoxLayout()
        ach_name_label = QLabel("进度:")
        ach_name_label.setFixedWidth(50)
        ach_name_label.setStyleSheet("color: #4ec9b0;")
        ach_layout.addWidget(ach_name_label)

        self.ach_bar = QProgressBar()
        self.ach_bar.setRange(0, 100)
        self.ach_bar.setTextVisible(False)
        self.ach_bar.setFixedHeight(12)
        self.ach_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid #555;
                border-radius: 5px;
                background: #333;
            }
            QProgressBar::chunk {
                background: #4ec9b0;
                border-radius: 5px;
            }
        """)
        ach_layout.addWidget(self.ach_bar)

        self.ach_percent_label = QLabel("0%")
        self.ach_percent_label.setFixedWidth(40)
        self.ach_percent_label.setAlignment(Qt.AlignRight)
        self.ach_percent_label.setStyleSheet("color: #4ec9b0;")
        ach_layout.addWidget(self.ach_percent_label)

        shop_layout.addLayout(ach_layout)

        layout.addWidget(shop_group)

        # 按钮区域
        btn_layout = QHBoxLayout()

        refresh_btn = QPushButton("刷新")
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #333;
                color: #d4d4d4;
                border: 1px solid #555;
                border-radius: 5px;
                padding: 8px 15px;
            }
            QPushButton:hover {
                background-color: #444;
            }
        """)
        refresh_btn.clicked.connect(self.update_display)
        btn_layout.addWidget(refresh_btn)

        close_btn = QPushButton("关闭")
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44747;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 15px;
            }
            QPushButton:hover {
                background-color: #d43d3d;
            }
        """)
        close_btn.clicked.connect(self.close)
        btn_layout.addWidget(close_btn)

        layout.addLayout(btn_layout)

    def update_display(self):
        """更新显示"""
        # 更新情绪状态
        if self.emotion:
            state = self.emotion.get_state()
            state_names = {
                "happy": "开心",
                "sad": "伤心",
                "angry": "生气",
                "tired": "疲惫",
                "hungry": "饥饿",
                "loving": "亲昵",
                "neutral": "平静",
            }
            state_name = state_names.get(state, "未知")
            self.state_label.setText(f"状态: {state_name}")

            # 更新情绪值
            values = self.emotion.get_all_values()
            for key, bar_info in self.emotion_bars.items():
                value = values.get(key, 0)
                bar_info["bar"].setValue(int(value))
                bar_info["value_label"].setText(f"{value:.0f}")

            # 更新心情分数
            mood_score = self.emotion.get_mood_score()
            self.mood_label.setText(f"心情分数: {mood_score:.0f}")

        # 更新成长状态
        if self.growth:
            level = self.growth.get_level()
            stage_name = self.growth.get_stage_name()
            exp_progress = self.growth.get_exp_progress()
            exp = self.growth.get_exp()
            exp_to_next = self.growth.get_exp_to_next_level()
            total_exp = self.growth.get_total_exp()

            self.level_label.setText(f"等级: Lv.{level}")
            self.stage_label.setText(f"阶段: {stage_name}")
            self.exp_bar.setValue(int(exp_progress))
            self.exp_label.setText(f"{exp}/{exp_to_next}")
            self.total_exp_label.setText(f"总经验: {total_exp}")

            # 更新统计数据
            stats = self.growth.get_stats()
            self.stats_labels["interactions"].setText(f"互动次数: {stats.get('total_interactions', 0)}")
            self.stats_labels["feeds"].setText(f"喂食次数: {stats.get('total_feeds', 0)}")
            self.stats_labels["plays"].setText(f"玩耍次数: {stats.get('total_plays', 0)}")
            self.stats_labels["streak"].setText(f"连续登录: {stats.get('daily_streak', 0)}天")

        # 更新金币
        if self.skin_shop:
            coins = self.skin_shop.get_coins()
            self.coins_label.setText(f"金币: {coins}")

        # 更新成就进度
        if self.achievement_system:
            progress = self.achievement_system.get_progress()
            total = progress.get("total", 0)
            unlocked = progress.get("unlocked", 0)
            percentage = progress.get("percentage", 0)
            self.achievement_label.setText(f"成就: {unlocked}/{total}")
            self.ach_bar.setValue(int(percentage))
            self.ach_percent_label.setText(f"{percentage:.0f}%")

    def closeEvent(self, event):
        """关闭事件"""
        self.panel_closed.emit()
        super().closeEvent(event)


# 测试代码
if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication
    from emotion_system import EmotionState
    from growth_system import GrowthSystem

    app = QApplication(sys.argv)

    # 创建系统
    emotion = EmotionState()
    growth = GrowthSystem()

    # 创建状态面板
    panel = StatusPanel(emotion_system=emotion, growth_system=growth)
    panel.show()

    sys.exit(app.exec())
