"""
动画管理器
统一管理 GIF 和 Lottie 动画，支持状态机切换
"""
import os
from typing import Optional, Dict, Any
from PyQt5.QtCore import QObject, QTimer, pyqtSignal
from PyQt5.QtGui import QPixmap
from lottie_renderer import LottieAnimation, LottieRenderer


class AnimationState:
    """动画状态"""

    def __init__(self, name: str, lottie_file: Optional[str] = None,
                 gif_file: Optional[str] = None, loop: bool = True,
                 speed: float = 1.0, next_state: Optional[str] = None):
        self.name = name
        self.lottie_file = lottie_file
        self.gif_file = gif_file
        self.loop = loop
        self.speed = speed
        self.next_state = next_state  # 动画结束后切换到的状态


class AnimationManager(QObject):
    """动画管理器 - 管理所有动画状态和播放"""

    # 信号
    frame_changed = pyqtSignal(QPixmap)
    state_changed = pyqtSignal(str)
    animation_finished = pyqtSignal(str)

    def __init__(self, asset_dir: str = "assets", parent=None):
        super().__init__(parent)
        self.asset_dir = asset_dir
        self.lottie_dir = os.path.join(asset_dir, "lottie")
        self.gif_dir = os.path.join(asset_dir, "images")

        # 状态定义
        self.states: Dict[str, AnimationState] = {}
        self.current_state: Optional[str] = None
        self.current_animation: Optional[LottieAnimation] = None
        self.current_renderer: Optional[LottieRenderer] = None

        # 帧缓存
        self.frame_cache: Dict[str, QPixmap] = {}
        self.cache_size = 60

        # 动画定时器
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_frame)

        # 当前帧
        self.current_frame = 0
        self.total_frames = 0

        # 默认状态
        self._setup_default_states()

    def _setup_default_states(self):
        """设置默认动画状态"""
        # 检查 Lottie 文件是否存在
        lottie_files = {
            "idle": "idle.json",
            "walk": "walk.json",
            "happy": "happy.json",
            "sad": "sad.json",
            "angry": "angry.gif",  # 可能没有 Lottie 版本
            "wave": "wave.json",
            "play": "play.json",
            "think": "think.json",
            "eat": "eat.json",
            "sleep": "sleep.json",
        }

        for state_name, filename in lottie_files.items():
            lottie_path = os.path.join(self.lottie_dir, filename)
            gif_path = os.path.join(self.gif_dir, filename.replace(".json", ".gif"))

            # 优先使用 Lottie，其次使用 GIF
            if os.path.exists(lottie_path):
                self.add_state(AnimationState(
                    name=state_name,
                    lottie_file=lottie_path,
                    loop=True
                ))
            elif os.path.exists(gif_path):
                self.add_state(AnimationState(
                    name=state_name,
                    gif_file=gif_path,
                    loop=True
                ))

    def add_state(self, state: AnimationState):
        """添加动画状态"""
        self.states[state.name] = state

    def set_state(self, state_name: str, force: bool = False):
        """设置当前动画状态"""
        if state_name not in self.states:
            print(f"未知状态: {state_name}")
            return False

        if self.current_state == state_name and not force:
            return True

        # 停止当前动画
        self.stop()

        # 切换状态
        self.current_state = state_name
        state = self.states[state_name]

        # 加载动画
        if state.lottie_file and os.path.exists(state.lottie_file):
            self._load_lottie(state.lottie_file, state.speed)
        elif state.gif_file and os.path.exists(state.gif_file):
            self._load_gif(state.gif_file)
        else:
            print(f"状态 {state_name} 没有可用的动画文件")
            return False

        # 发送状态变化信号
        self.state_changed.emit(state_name)
        return True

    def _load_lottie(self, file_path: str, speed: float = 1.0):
        """加载 Lottie 动画"""
        try:
            self.current_animation = LottieAnimation(file_path=file_path)
            self.current_renderer = LottieRenderer(self.current_animation, fps=30)

            # 设置帧率
            fps = int(30 * speed)
            self.timer.setInterval(1000 // fps)

            # 开始播放
            self.current_frame = 0
            self.total_frames = self.current_animation.total_frames
            self.timer.start()

        except Exception as e:
            print(f"加载 Lottie 动画失败: {e}")
            self.current_animation = None
            self.current_renderer = None

    def _load_gif(self, file_path: str):
        """加载 GIF 动画（通过 QMovie）"""
        # 这里需要与现有的 QMovie 系统集成
        # 暂时返回 None，由调用者处理
        pass

    def _update_frame(self):
        """更新帧"""
        if not self.current_animation or not self.current_renderer:
            return

        # 渲染当前帧
        pixmap = self.current_renderer.render_frame(self.current_frame)

        # 发送帧变化信号
        self.frame_changed.emit(pixmap)

        # 更新帧计数
        self.current_frame += 1
        if self.current_frame >= self.total_frames:
            # 动画结束
            state = self.states.get(self.current_state)
            if state and state.loop:
                # 循环播放
                self.current_frame = 0
            elif state and state.next_state:
                # 切换到下一个状态
                self.set_state(state.next_state)
            else:
                # 停止动画
                self.animation_finished.emit(self.current_state)
                self.stop()

    def get_current_frame(self) -> Optional[QPixmap]:
        """获取当前帧"""
        if self.current_renderer:
            return self.current_renderer.render_frame(self.current_frame)
        return None

    def pause(self):
        """暂停动画"""
        self.timer.stop()

    def resume(self):
        """恢复动画"""
        if self.current_state and self.current_state in self.states:
            self.timer.start()

    def stop(self):
        """停止动画"""
        self.timer.stop()
        self.current_frame = 0

    def get_state(self) -> Optional[str]:
        """获取当前状态"""
        return self.current_state

    def get_available_states(self) -> list:
        """获取可用状态列表"""
        return list(self.states.keys())

    def has_state(self, state_name: str) -> bool:
        """检查状态是否存在"""
        return state_name in self.states


# 状态机集成
class PetStateMachine:
    """宠物状态机 - 管理状态转换逻辑"""

    # 状态定义
    STATES = [
        "idle",      # 空闲
        "walk",      # 行走
        "happy",     # 开心
        "sad",       # 伤心
        "angry",     # 生气
        "wave",      # 招手
        "play",      # 玩耍
        "think",     # 思考
        "eat",       # 吃东西
        "sleep",     # 睡觉
    ]

    # 状态转换规则
    TRANSITIONS = {
        # 触发条件: (源状态, 目标状态)
        "feed":      ("idle", "eat"),
        "pet":       ("*", "happy"),
        "ignore":    ("happy", "sad"),
        "wake":      ("sleep", "idle"),
        "play":      ("idle", "play"),
        "think":     ("idle", "think"),
        "wave":      ("idle", "wave"),
        "walk":      ("idle", "walk"),
        "rest":      ("*", "idle"),
    }

    # main.py 的动画状态名 → 状态机状态名 映射
    STATE_ALIAS = {
        "idle":          "idle",
        "running-right": "walk",
        "running-left":  "walk",
        "waving":        "wave",
        "jumping":       "play",
        "failed":        "sad",
        "waiting":       "think",
        "running":       "happy",
        "review":        "eat",
    }

    def __init__(self, animation_manager: AnimationManager):
        self.anim_manager = animation_manager
        self.current_state = "idle"
        self.state_history = []

    def normalize_state(self, state_name: str) -> str:
        """将 main.py 的状态名映射为状态机状态名"""
        return self.STATE_ALIAS.get(state_name, state_name)

    def can_transition(self, from_state: str, to_state: str) -> bool:
        """检查从 from_state 到 to_state 是否存在允许的转换规则

        返回 True 表示有匹配的转换规则；False 表示没有明确规则（不一定禁止）。
        """
        # 先做别名归一化
        from_sm = self.normalize_state(from_state)
        to_sm = self.normalize_state(to_state)

        # 相同状态总是允许
        if from_sm == to_sm:
            return True

        # 检查所有转换规则
        for _event, (source, target) in self.TRANSITIONS.items():
            source_ok = (source == "*" or source == from_sm)
            target_ok = (target == to_sm)
            if source_ok and target_ok:
                return True

        return False

    def set_state_direct(self, state_name: str):
        """直接设置状态机内部状态（不触发动画切换，仅同步跟踪）

        用于 main.py 的 set_state 在切换动画后同步状态机。
        """
        sm_state = self.normalize_state(state_name)
        if sm_state in self.STATES:
            # 记录历史
            if self.current_state != sm_state:
                self.state_history.append(self.current_state)
                if len(self.state_history) > 10:
                    self.state_history.pop(0)
            self.current_state = sm_state

    def trigger(self, event: str) -> bool:
        """触发状态转换"""
        if event not in self.TRANSITIONS:
            print(f"未知事件: {event}")
            return False

        source, target = self.TRANSITIONS[event]

        # 检查源状态是否匹配
        if source != "*" and source != self.current_state:
            print(f"状态不匹配: 当前 {self.current_state}, 需要 {source}")
            return False

        # 执行状态转换
        self._transition_to(target)
        return True

    def _transition_to(self, target: str):
        """转换到目标状态"""
        if target not in self.STATES:
            print(f"未知目标状态: {target}")
            return

        # 记录历史
        self.state_history.append(self.current_state)
        if len(self.state_history) > 10:
            self.state_history.pop(0)

        # 切换状态
        self.current_state = target
        self.anim_manager.set_state(target)

        print(f"状态转换: {self.state_history[-1] if self.state_history else 'init'} -> {target}")

    def get_state(self) -> str:
        """获取当前状态"""
        return self.current_state

    def get_history(self) -> list:
        """获取状态历史"""
        return self.state_history.copy()


# 测试代码
if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication, QMainWindow, QLabel, QVBoxLayout, QWidget, QPushButton

    app = QApplication(sys.argv)

    # 创建主窗口
    window = QMainWindow()
    window.setWindowTitle("动画管理器测试")
    window.setGeometry(100, 100, 400, 300)

    # 创建中心部件
    central = QWidget()
    layout = QVBoxLayout(central)

    # 创建动画显示标签
    anim_label = QLabel()
    anim_label.setAlignment(Qt.AlignCenter)
    layout.addWidget(anim_label)

    # 创建动画管理器
    anim_manager = AnimationManager()

    # 连接信号
    def update_frame(pixmap):
        anim_label.setPixmap(pixmap)

    anim_manager.frame_changed.connect(update_frame)

    # 创建按钮
    states = ["idle", "happy", "sad", "wave", "play"]
    for state in states:
        btn = QPushButton(state)
        btn.clicked.connect(lambda checked, s=state: anim_manager.set_state(s))
        layout.addWidget(btn)

    window.setCentralWidget(central)
    window.show()

    # 设置初始状态
    anim_manager.set_state("idle")

    sys.exit(app.exec())
