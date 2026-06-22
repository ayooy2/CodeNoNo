"""
Lottie 动画测试脚本
测试 Lottie 渲染器和动画管理器
"""
import sys
import os
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QLabel, QVBoxLayout, QWidget,
    QPushButton, QHBoxLayout, QGroupBox, QGridLayout
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QPixmap

from animation_manager import AnimationManager, PetStateMachine


class LottieTestWindow(QMainWindow):
    """Lottie 测试窗口"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Lottie 动画测试 - CodeNoNo")
        self.setGeometry(100, 100, 600, 500)

        # 创建中心部件
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # 动画显示区域
        self.anim_label = QLabel("动画显示区域")
        self.anim_label.setAlignment(Qt.AlignCenter)
        self.anim_label.setMinimumSize(200, 200)
        self.anim_label.setStyleSheet("border: 2px solid gray; background-color: #f0f0f0;")
        layout.addWidget(self.anim_label)

        # 状态信息
        self.status_label = QLabel("当前状态: 无")
        self.status_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_label)

        # 动画控制按钮
        control_group = QGroupBox("动画控制")
        control_layout = QGridLayout()

        # 动画状态按钮
        states = ["idle", "happy", "sad", "wave", "play", "eat", "think", "sleep"]
        row, col = 0, 0
        for state in states:
            btn = QPushButton(state)
            btn.clicked.connect(lambda checked, s=state: self.set_animation(s))
            control_layout.addWidget(btn, row, col)
            col += 1
            if col >= 4:
                col = 0
                row += 1

        control_group.setLayout(control_layout)
        layout.addWidget(control_group)

        # 状态机控制
        sm_group = QGroupBox("状态机控制")
        sm_layout = QHBoxLayout()

        events = ["feed", "pet", "ignore", "wake", "play", "think", "wave", "walk", "rest"]
        for event in events:
            btn = QPushButton(event)
            btn.clicked.connect(lambda checked, e=event: self.trigger_event(e))
            sm_layout.addWidget(btn)

        sm_group.setLayout(sm_layout)
        layout.addWidget(sm_group)

        # 播放控制
        play_group = QGroupBox("播放控制")
        play_layout = QHBoxLayout()

        self.pause_btn = QPushButton("暂停")
        self.pause_btn.clicked.connect(self.toggle_pause)
        play_layout.addWidget(self.pause_btn)

        self.stop_btn = QPushButton("停止")
        self.stop_btn.clicked.connect(self.stop_animation)
        play_layout.addWidget(self.stop_btn)

        play_group.setLayout(play_layout)
        layout.addWidget(play_group)

        # 初始化动画管理器和状态机
        self.anim_manager = AnimationManager()
        self.state_machine = PetStateMachine(self.anim_manager)

        # 连接信号
        self.anim_manager.frame_changed.connect(self.update_frame)
        self.anim_manager.state_changed.connect(self.update_state)

        # 暂停状态
        self.is_paused = False

        # 设置初始状态
        self.anim_manager.set_state("idle")

    def set_animation(self, state: str):
        """设置动画状态"""
        self.anim_manager.set_state(state)
        self.is_paused = False
        self.pause_btn.setText("暂停")

    def trigger_event(self, event: str):
        """触发状态机事件"""
        success = self.state_machine.trigger(event)
        if not success:
            self.status_label.setText(f"事件 {event} 触发失败")

    def update_frame(self, pixmap: QPixmap):
        """更新动画帧"""
        self.anim_label.setPixmap(pixmap)

    def update_state(self, state: str):
        """更新状态显示"""
        self.status_label.setText(f"当前状态: {state}")

    def toggle_pause(self):
        """切换暂停状态"""
        if self.is_paused:
            self.anim_manager.resume()
            self.pause_btn.setText("暂停")
        else:
            self.anim_manager.pause()
            self.pause_btn.setText("播放")
        self.is_paused = not self.is_paused

    def stop_animation(self):
        """停止动画"""
        self.anim_manager.stop()
        self.is_paused = False
        self.pause_btn.setText("暂停")


def main():
    """主函数"""
    app = QApplication(sys.argv)

    # 设置应用样式
    app.setStyle("Fusion")

    # 创建并显示测试窗口
    window = LottieTestWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
