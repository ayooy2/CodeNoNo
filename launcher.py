"""
超能NoNo桌宠 - 启动器
带调试控制台，可观察运行状态
"""

import sys
import json
from pathlib import Path
from datetime import datetime
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QPushButton, QTextEdit, QLabel,
                             QGroupBox, QProgressBar, QSplitter, QFrame)
from PyQt5.QtCore import Qt, QTimer, QProcess, pyqtSignal
from PyQt5.QtGui import QFont, QColor, QIcon


class LogConsole(QTextEdit):
    """日志控制台"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setReadOnly(True)
        self.setFont(QFont("Consolas", 10))
        self.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                border: 1px solid #333;
                border-radius: 5px;
                padding: 5px;
            }
        """)

    def log(self, message, level="INFO"):
        """添加日志"""
        timestamp = datetime.now().strftime("%H:%M:%S")

        color_map = {
            "INFO": "#d4d4d4",
            "SUCCESS": "#4ec9b0",
            "WARNING": "#dcdcaa",
            "ERROR": "#f44747",
            "DEBUG": "#569cd6"
        }

        color = color_map.get(level, "#d4d4d4")

        html = f'''
        <div style="margin: 2px 0;">
            <span style="color: #666;">[{timestamp}]</span>
            <span style="color: {color}; font-weight: bold;">[{level}]</span>
            <span style="color: {color};">{message}</span>
        </div>
        '''

        self.append(html)
        # 滚动到底部
        scrollbar = self.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())


class StatusPanel(QWidget):
    """状态面板"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        # 宠物状态组
        pet_group = QGroupBox("宠物状态")
        pet_layout = QVBoxLayout()

        # 心情
        self.happiness_bar = self.create_progress_bar("心情", "#FF6B9D")
        pet_layout.addWidget(self.happiness_bar)

        # 精力
        self.energy_bar = self.create_progress_bar("精力", "#4ec9b0")
        pet_layout.addWidget(self.energy_bar)

        # 饥饿
        self.hunger_bar = self.create_progress_bar("饥饿", "#dcdcaa")
        pet_layout.addWidget(self.hunger_bar)

        pet_group.setLayout(pet_layout)
        layout.addWidget(pet_group)

        # 系统信息组
        sys_group = QGroupBox("系统信息")
        sys_layout = QVBoxLayout()

        self.state_label = QLabel("当前状态: 待机")
        self.state_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        sys_layout.addWidget(self.state_label)

        self.interaction_label = QLabel("互动次数: 0")
        sys_layout.addWidget(self.interaction_label)

        self.days_label = QLabel("在一起: 0 天")
        sys_layout.addWidget(self.days_label)

        sys_group.setLayout(sys_layout)
        layout.addWidget(sys_group)

        # 动画预览组
        anim_group = QGroupBox("动画预览")
        anim_layout = QVBoxLayout()

        self.anim_label = QLabel()
        self.anim_label.setFixedSize(150, 150)
        self.anim_label.setAlignment(Qt.AlignCenter)
        self.anim_label.setStyleSheet("border: 1px solid #ccc; background: white;")
        anim_layout.addWidget(self.anim_label, alignment=Qt.AlignCenter)

        anim_group.setLayout(anim_layout)
        layout.addWidget(anim_group)

        layout.addStretch()

    def create_progress_bar(self, name, color):
        """创建进度条"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 5, 0, 5)

        label = QLabel(f"{name}: 100%")
        layout.addWidget(label)

        bar = QProgressBar()
        bar.setMaximum(100)
        bar.setValue(100)
        bar.setFixedHeight(15)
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
        layout.addWidget(bar)

        widget.label = label
        widget.bar = bar
        return widget

    def update_stats(self, happiness, energy, hunger):
        """更新状态显示"""
        self.happiness_bar.label.setText(f"心情: {happiness}%")
        self.happiness_bar.bar.setValue(happiness)

        self.energy_bar.label.setText(f"精力: {energy}%")
        self.energy_bar.bar.setValue(energy)

        self.hunger_bar.label.setText(f"饥饿: {hunger}%")
        self.hunger_bar.bar.setValue(hunger)

    def update_state(self, state):
        """更新状态文字"""
        state_names = {
            "idle": "待机",
            "walk": "走动",
            "sleep": "睡觉",
            "play": "玩耍",
            "eat": "进食",
            "happy": "开心",
            "sad": "伤心",
            "angry": "生气",
            "think": "思考",
            "wave": "打招呼"
        }
        name = state_names.get(state, state)
        self.state_label.setText(f"当前状态: {name}")

    def update_interactions(self, count):
        """更新互动次数"""
        self.interaction_label.setText(f"互动次数: {count}")

    def update_days(self, days):
        """更新在一起天数"""
        self.days_label.setText(f"在一起: {days} 天")


class LauncherWindow(QMainWindow):
    """启动器主窗口"""

    def __init__(self):
        super().__init__()
        self.pet_process = None
        self.init_ui()
        self.setup_timers()

        # 初始日志
        self.console.log("超能NoNo桌宠启动器 v2.0", "INFO")
        self.console.log("正在初始化...", "INFO")
        self.check_environment()

    def init_ui(self):
        """初始化界面"""
        self.setWindowTitle("超能NoNo桌宠 - 控制台")
        self.setMinimumSize(800, 600)

        # 中央部件
        central = QWidget()
        self.setCentralWidget(central)

        # 主布局
        main_layout = QHBoxLayout(central)

        # 分割器
        splitter = QSplitter(Qt.Horizontal)

        # 左侧：控制台
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)

        # 控制按钮
        btn_layout = QHBoxLayout()

        self.start_btn = QPushButton("启动桌宠")
        self.start_btn.setStyleSheet("""
            QPushButton {
                background: #4ec9b0;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px 20px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: #45a89a;
            }
            QPushButton:disabled {
                background: #666;
            }
        """)
        self.start_btn.clicked.connect(self.start_pet)
        btn_layout.addWidget(self.start_btn)

        self.stop_btn = QPushButton("停止桌宠")
        self.stop_btn.setEnabled(False)
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background: #f44747;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px 20px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: #d43d3d;
            }
            QPushButton:disabled {
                background: #666;
            }
        """)
        self.stop_btn.clicked.connect(self.stop_pet)
        btn_layout.addWidget(self.stop_btn)

        self.clear_btn = QPushButton("清除日志")
        self.clear_btn.setStyleSheet("""
            QPushButton {
                background: #569cd6;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px 20px;
                font-size: 14px;
            }
            QPushButton:hover {
                background: #4a8ac4;
            }
        """)
        self.clear_btn.clicked.connect(lambda: self.console.clear())
        btn_layout.addWidget(self.clear_btn)

        left_layout.addLayout(btn_layout)

        # 日志控制台
        self.console = LogConsole()
        left_layout.addWidget(self.console)

        # 快捷操作
        quick_group = QGroupBox("快捷操作")
        quick_layout = QHBoxLayout()

        quick_btns = [
            ("喂食", lambda: self.send_command("feed")),
            ("玩耍", lambda: self.send_command("play")),
            ("睡觉", lambda: self.send_command("sleep")),
            ("打招呼", lambda: self.send_command("wave")),
        ]

        for text, callback in quick_btns:
            btn = QPushButton(text)
            btn.setStyleSheet("""
                QPushButton {
                    background: #333;
                    color: #d4d4d4;
                    border: 1px solid #555;
                    border-radius: 3px;
                    padding: 8px 15px;
                }
                QPushButton:hover {
                    background: #444;
                }
            """)
            btn.clicked.connect(callback)
            quick_layout.addWidget(btn)

        quick_group.setLayout(quick_layout)
        left_layout.addWidget(quick_group)

        splitter.addWidget(left_widget)

        # 右侧：状态面板
        self.status_panel = StatusPanel()
        splitter.addWidget(self.status_panel)

        # 设置分割比例
        splitter.setSizes([500, 300])

        main_layout.addWidget(splitter)

        # 状态栏
        self.statusBar().showMessage("就绪")

    def setup_timers(self):
        """设置定时器"""
        # 状态更新定时器
        self.status_timer = QTimer()
        self.status_timer.timeout.connect(self.update_status)
        self.status_timer.start(1000)

    def check_environment(self):
        """检查运行环境"""
        base_path = Path(__file__).parent

        # 检查主程序
        main_py = base_path / "main.py"
        if main_py.exists():
            self.console.log("main.py 存在", "SUCCESS")
        else:
            self.console.log("main.py 不存在!", "ERROR")

        # 检查动画资源
        images_path = base_path / "assets" / "images"
        if images_path.exists():
            gif_files = list(images_path.glob("*.gif"))
            self.console.log(f"找到 {len(gif_files)} 个动画文件", "SUCCESS")
            for gif in gif_files:
                self.console.log(f"  - {gif.name}", "DEBUG")
        else:
            self.console.log("动画目录不存在!", "ERROR")

        # 检查配置文件
        config_path = base_path / "config.json"
        if config_path.exists():
            self.console.log("配置文件存在", "SUCCESS")
        else:
            self.console.log("配置文件不存在，将使用默认配置", "WARNING")

        # 检查依赖
        try:
            import PyQt5
            self.console.log(f"PyQt5 版本: {PyQt5.QtCore.PYQT_VERSION_STR}", "SUCCESS")
        except ImportError:
            self.console.log("PyQt5 未安装!", "ERROR")

        try:
            from PIL import Image
            self.console.log("Pillow 已安装", "SUCCESS")
        except ImportError:
            self.console.log("Pillow 未安装", "WARNING")

        self.console.log("环境检查完成", "INFO")
        self.statusBar().showMessage("环境检查完成")

    def start_pet(self):
        """启动桌宠"""
        self.console.log("正在启动桌宠...", "INFO")

        self.pet_process = QProcess(self)
        self.pet_process.setProcessChannelMode(QProcess.MergedChannels)
        self.pet_process.readyReadStandardOutput.connect(self.read_process_output)
        self.pet_process.finished.connect(self.on_pet_finished)

        python_path = sys.executable
        script_path = str(Path(__file__).parent / "main.py")

        self.console.log(f"Python: {python_path}", "DEBUG")
        self.console.log(f"脚本: {script_path}", "DEBUG")

        self.pet_process.start(python_path, [script_path])

        if self.pet_process.waitForStarted(3000):
            self.console.log("桌宠启动成功!", "SUCCESS")
            self.start_btn.setEnabled(False)
            self.stop_btn.setEnabled(True)
            self.statusBar().showMessage("桌宠运行中")
        else:
            self.console.log("桌宠启动失败!", "ERROR")

    def stop_pet(self):
        """停止桌宠"""
        if self.pet_process and self.pet_process.state() != QProcess.NotRunning:
            self.console.log("正在停止桌宠...", "INFO")
            self.pet_process.kill()
            self.pet_process.waitForFinished(3000)

    def on_pet_finished(self, exit_code, exit_status):
        """桌宠进程结束"""
        self.console.log(f"桌宠已停止 (退出码: {exit_code})", "WARNING")
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.statusBar().showMessage("桌宠已停止")

    def read_process_output(self):
        """读取进程输出"""
        if self.pet_process:
            output = self.pet_process.readAllStandardOutput().data().decode('utf-8', errors='ignore')
            for line in output.strip().split('\n'):
                if line.strip():
                    self.console.log(line.strip(), "DEBUG")

    def send_command(self, command):
        """发送命令到桌宠"""
        self.console.log(f"发送命令: {command}", "INFO")
        # 这里可以通过文件或socket与桌宠通信
        # 暂时只显示日志

    def update_status(self):
        """更新状态显示（模拟）"""
        # 读取记忆文件
        memory_path = Path(__file__).parent / "data" / "memory.json"
        if memory_path.exists():
            try:
                with open(memory_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    stats = data.get("stats", {})
                    clicks = stats.get("total_clicks", 0)
                    self.status_panel.update_interactions(clicks)

                    if stats.get("first_meet"):
                        first = datetime.strptime(stats["first_meet"], "%Y-%m-%d %H:%M:%S")
                        days = (datetime.now() - first).days
                        self.status_panel.update_days(days)
            except:
                pass

    def closeEvent(self, event):
        """关闭事件"""
        self.stop_pet()
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # 暗色主题
    from PyQt5.QtGui import QPalette
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(45, 45, 48))
    palette.setColor(QPalette.WindowText, QColor(204, 204, 204))
    palette.setColor(QPalette.Base, QColor(30, 30, 30))
    palette.setColor(QPalette.AlternateBase, QColor(45, 45, 48))
    palette.setColor(QPalette.ToolTipBase, QColor(255, 255, 255))
    palette.setColor(QPalette.ToolTipText, QColor(255, 255, 255))
    palette.setColor(QPalette.Text, QColor(204, 204, 204))
    palette.setColor(QPalette.Button, QColor(51, 51, 55))
    palette.setColor(QPalette.ButtonText, QColor(204, 204, 204))
    palette.setColor(QPalette.BrightText, QColor(255, 0, 0))
    palette.setColor(QPalette.Link, QColor(42, 130, 218))
    palette.setColor(QPalette.Highlight, QColor(42, 130, 218))
    palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
    app.setPalette(palette)

    window = LauncherWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
