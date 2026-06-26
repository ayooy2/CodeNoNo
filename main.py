"""
CodeNoNo 桌宠
右键长按拖动 · 八方向遮挡检测 · 聊天气泡 · 手势识别
Lottie 骨骼动画支持
"""

import os
import sys
import time
import random
import json
import subprocess
from pathlib import Path
from PyQt5.QtWidgets import QApplication, QLabel, QWidget, QMenu, QAction, QMessageBox, QGraphicsDropShadowEffect, QSystemTrayIcon
from PyQt5.QtGui import QMovie, QPainter, QColor, QPen, QFont, QFontMetrics, QPolygon, QPixmap, QIcon
from PyQt5.QtCore import Qt, QTimer, QSize, QRect, QPoint

from gesture import GestureDetector
from sound_manager import SoundManager
from skin_manager import SkinManager
from settings_dialog import SettingsDialog
from ai_chat import AIChat
from ai_brain import AIBrain
from animation_manager import AnimationManager, PetStateMachine
from emotion_system import EmotionState
from growth_system import GrowthSystem
from chat_dialog import ChatDialog
from status_panel import StatusPanel
from reminder_system import ReminderSystem
from achievement_system import AchievementSystem
from data_manager import DataManager, atomic_json_save
from festival_system import FestivalSystem
from random_event import RandomEventSystem
from scene_perception import ScenePerception
from performance_optimizer import PerformanceOptimizer


# ==================== 工具函数 ====================

def get_screen_geometry():
    """安全获取屏幕几何信息，避免primaryScreen()返回None"""
    screen = QApplication.primaryScreen()
    if screen is None:
        # 无显示器时返回默认值
        from PyQt5.QtCore import QRect
        return QRect(0, 0, 1920, 1080)
    return screen.availableGeometry()


# ==================== 状态定义 ====================

STATES = {
    "idle":          {"gif": "idle.gif",          "desc": "默认悬浮"},
    "running-right": {"gif": "walk.gif",          "desc": "向右移动"},
    "running-left":  {"gif": "angry.gif",         "desc": "向左移动"},
    "waving":        {"gif": "wave.gif",          "desc": "招手"},
    "jumping":       {"gif": "play.gif",          "desc": "跳跃"},
    "failed":        {"gif": "sad.gif",           "desc": "失败"},
    "waiting":       {"gif": "think.gif",         "desc": "等待"},
    "running":       {"gif": "happy.gif",         "desc": "处理中"},
    "review":        {"gif": "eat.gif",           "desc": "检查"},
}

# Lottie 动画状态映射
LOTTIE_STATES = {
    "idle": "idle",
    "walk": "walk",
    "happy": "happy",
    "sad": "sad",
    "angry": "angry",
    "wave": "wave",
    "play": "play",
    "think": "think",
    "eat": "eat",
    "sleep": "sleep",
}

IDLE_STATES = ["idle", "waving", "jumping", "failed", "waiting", "running", "review"]

# 喂食食物列表（emoji + 名称）
FEED_FOODS = [
    {"emoji": "🍖", "name": "烤肉"},
    {"emoji": "🍣", "name": "寿司"},
    {"emoji": "🍰", "name": "蛋糕"},
    {"emoji": "🍩", "name": "甜甜圈"},
    {"emoji": "🍙", "name": "饭团"},
    {"emoji": "🍪", "name": "饼干"},
    {"emoji": "🍎", "name": "苹果"},
    {"emoji": "🧁", "name": "纸杯蛋糕"},
    {"emoji": "🍜", "name": "拉面"},
    {"emoji": "🥞", "name": "松饼"},
]

TEST_MESSAGES = [
    "你好呀！", "喵～", "今天天气不错", "在写代码吗？",
    "记得休息一下哦", "加油！", "有什么需要帮忙的吗？", "我在这里陪你～",
]


class ChatBubble(QWidget):
    """聊天气泡"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.message = ""
        self.opacity = 1.0
        self.direction = "top"
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)

        self.hide_timer = QTimer()
        self.hide_timer.setSingleShot(True)
        self.hide_timer.timeout.connect(self.start_fade)

        self.fade_timer = QTimer()
        self.fade_timer.timeout.connect(self.fade_out)

    def show_message(self, text, pet_x, pet_y, pet_w, pet_h, duration=3000):
        self.message = text
        self.opacity = 1.0

        screen = get_screen_geometry()
        pet_center_x = pet_x + pet_w / 2

        if pet_center_x < screen.left() + screen.width() * 0.3:
            self.direction = "right"
        elif pet_center_x > screen.left() + screen.width() * 0.7:
            self.direction = "left"
        else:
            self.direction = "top"

        # 使用 QFontMetrics 计算实际文本宽度（正确处理中文字符）
        font = QFont("Microsoft YaHei", 10)
        metrics = QFontMetrics(font)
        text_width = metrics.horizontalAdvance(text)
        bubble_w = max(100, min(text_width + 50, 250))
        bubble_h = max(40, metrics.height() + 20)

        if self.direction == "top":
            bx = pet_x + pet_w / 2 - bubble_w / 2
            by = pet_y - bubble_h - 12
        elif self.direction == "right":
            bx = pet_x + pet_w + 8
            by = pet_y + pet_h / 2 - bubble_h / 2
        else:
            bx = pet_x - bubble_w - 8
            by = pet_y + pet_h / 2 - bubble_h / 2

        bx = max(screen.left(), min(bx, screen.right() - bubble_w))
        by = max(screen.top(), min(by, screen.bottom() - bubble_h))

        self.setGeometry(int(bx), int(by), bubble_w, bubble_h)
        self.show()
        self.update()
        self.hide_timer.start(duration)

    def start_fade(self):
        self.fade_timer.start(30)

    def fade_out(self):
        self.opacity -= 0.08
        if self.opacity <= 0:
            self.fade_timer.stop()
            self.hide()
            self.message = ""
        else:
            self.update()

    def paintEvent(self, event):
        if not self.message:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setOpacity(self.opacity)
        w, h = self.width(), self.height()

        # 渐变背景
        from PyQt5.QtGui import QRadialGradient
        gradient = QRadialGradient(w/2, h/2, max(w, h)/2)
        gradient.setColorAt(0, QColor(40, 40, 40, 240))
        gradient.setColorAt(1, QColor(25, 25, 25, 220))
        painter.setBrush(gradient)
        painter.setPen(QPen(QColor(64, 202, 255, 180), 1.5))
        painter.drawRoundedRect(QRect(0, 0, w, h), 10, 10)

        # 三角形
        if self.direction == "top":
            tri = QPolygon([QPoint(w//2-6, h), QPoint(w//2+6, h), QPoint(w//2, h+10)])
        elif self.direction == "right":
            tri = QPolygon([QPoint(0, h//2-6), QPoint(0, h//2+6), QPoint(-10, h//2)])
        else:
            tri = QPolygon([QPoint(w, h//2-6), QPoint(w, h//2+6), QPoint(w+10, h//2)])
        painter.drawPolygon(tri)

        # 文字阴影
        painter.setPen(QColor(0, 0, 0, 80))
        painter.setFont(QFont("Microsoft YaHei", 10))
        painter.drawText(QRect(1, 1, w, h), Qt.AlignCenter, self.message)
        # 文字
        painter.setPen(QColor(236, 246, 255))
        painter.drawText(QRect(0, 0, w, h), Qt.AlignCenter, self.message)
        painter.end()


class CodeNoNo(QWidget):
    """CodeNoNo 桌宠 - 支持 Lottie 骨骼动画"""

    def __init__(self):
        super().__init__()

        self.base_path = Path(__file__).parent
        self.gif_path = self.base_path / "assets" / "images"

        self.setWindowFlags(
            Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)

        self.pet_w = 96
        self.pet_h = 104
        self.current_state = "idle"
        self.current_movie = None

        # Lottie 动画管理器
        self.anim_manager = AnimationManager(str(self.base_path / "assets"))
        self.state_machine = PetStateMachine(self.anim_manager)
        # 强制使用GIF动画模式（NoNo原始形象）
        self.use_lottie = False

        # 连接 Lottie 信号（仅在Lottie模式下使用）
        if self.use_lottie:
            self.anim_manager.frame_changed.connect(self._on_lottie_frame)
            self.anim_manager.state_changed.connect(self._on_lottie_state_changed)
            print("Lottie 动画模式已启用")
        else:
            print("使用 GIF 动画模式（NoNo原始形象）")

        # 拖拽
        self._right_dragging = False
        self._right_drag_start = None
        self._last_drag_pos = None
        self._press_pos = None

        # 遮挡
        self._is_hidden = False

        # 动画计数
        self._play_count = 0
        self._max_plays = 2
        self._is_playing_action = False

        # 点击防抖（500ms内不能重复点击）
        self._last_click_time = 0
        self._click_cooldown = 0.5

        # 退出标志（防止 QTimer.singleShot 回调访问已销毁对象）
        self._quitting = False

        # 恢复idle状态的定时器（可取消，避免动画冲突）
        self._restore_idle_timer = QTimer()
        self._restore_idle_timer.setSingleShot(True)
        self._restore_idle_timer.timeout.connect(lambda: self.set_state("idle"))

        # 玩耍冷却时间（15秒）
        self._last_play_time = 0
        self._play_cooldown = 15

        # 手势召唤状态
        self._gesture_calling = False
        self._move_target = None
        self._move_timer = QTimer()
        self._move_timer.timeout.connect(self._move_step)
        # 移动定时器按需启动，避免空转浪费CPU

        # 边缘回归：非边缘区域 8 秒后移动到最近竖向边缘
        self._edge_margin = 50  # 边缘判定距离
        self._edge_wait_ms = 8000  # 等待时间
        self._edge_timer = QTimer()
        self._edge_timer.setSingleShot(True)
        self._edge_timer.timeout.connect(self._move_to_nearest_edge)

        self.init_ui()

        # 窗口阴影
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(12)
        shadow.setColor(QColor(0, 0, 0, 60))
        shadow.setOffset(2, 2)
        self.setGraphicsEffect(shadow)

        # 配置（提前加载，供子系统使用）
        self.config = self._load_config()

        # 加载动画
        # 始终初始化movies字典，以防Lottie没有某个状态时使用GIF备用
        self.movies = {}
        if not self.use_lottie:
            self.load_movies()

        self.set_state("idle")

        self.bubble = ChatBubble()

        # 音效管理
        self.sound = SoundManager(self.base_path / "assets")

        # 皮肤管理
        self.skin_mgr = SkinManager(self.base_path / "assets")

        # AI 对话
        self.ai_chat = AIChat(self.base_path / "config" / "ai_config.json")

        # AI大脑（增强版）
        self.ai_brain = AIBrain(self.base_path / "config" / "ai_brain_config.json")
        self.ai_brain.emotion_detected.connect(self._on_user_emotion_detected)

        # 情绪系统
        self.emotion = EmotionState(self.base_path / "data" / "emotion.json")
        self.emotion.state_changed.connect(self._on_emotion_state_changed)

        # 成长系统
        self.growth = GrowthSystem(self.base_path / "data" / "growth.json")
        self.growth.level_up.connect(self._on_level_up)
        self.growth.exp_gained.connect(self._on_exp_gained)

        # 检查每日登录
        self.growth.check_daily_login()

        # 喂食冷却（10秒）
        self._feed_cooldown_active = False
        self._feed_cooldown_timer = QTimer()
        self._feed_cooldown_timer.setSingleShot(True)
        self._feed_cooldown_timer.timeout.connect(self._on_feed_cooldown_end)

        # 对话窗口（延迟创建）
        self.chat_dialog = None

        # 状态面板（延迟创建）
        self.status_panel = None

        # 提醒系统
        self.reminder_system = ReminderSystem(self.base_path / "data" / "reminders.json")
        self.reminder_system.reminder_triggered.connect(self._on_reminder_triggered)

        # 成就系统
        self.achievement_system = AchievementSystem(self.base_path / "data" / "achievements.json")
        self.achievement_system.achievement_unlocked.connect(self._on_achievement_unlocked)
        # 情绪变化时同步 max_happiness 到成就系统（用于情绪大师成就）
        self.emotion.emotion_changed.connect(
            lambda state, values: self.achievement_system.update_happiness(int(values.get("happiness", 0)))
        )

        # 数据管理器
        self.data_manager = DataManager(self.base_path)

        # 节日系统
        self.festival_system = FestivalSystem(self.base_path / "data" / "festivals.json")
        self.festival_system.festival_detected.connect(self._on_festival_detected)
        self.festival_system.festival_reward.connect(self._on_festival_reward)

        # 随机事件系统
        self.random_event_system = RandomEventSystem(self.base_path / "data" / "random_events.json")
        self.random_event_system.event_triggered.connect(self._on_random_event)
        # 定期同步stats到随机事件系统（每30秒）
        self._sync_stats_timer = QTimer()
        self._sync_stats_timer.timeout.connect(self._sync_stats_to_random_event)
        self._sync_stats_timer.start(30000)
        # 初始同步
        self._sync_stats_to_random_event()

        # 场景感知系统
        self.scene_perception = ScenePerception(self)
        self.scene_perception.user_state_changed.connect(self._on_user_state_changed)
        self.scene_perception.time_context_changed.connect(self._on_time_context_changed)

        # 性能优化器
        self.performance_optimizer = PerformanceOptimizer(self)
        self.performance_optimizer.memory_warning.connect(self._on_memory_warning)
        self.performance_optimizer.optimization_done.connect(self._on_optimization_done)

        # 系统托盘
        self.setup_system_tray()

        # 设置对话框（延迟创建）
        self.settings_dlg = None

        # 应用保存的配置到运行中的组件
        opacity = self.config.get("opacity", 100)
        if opacity != 100:
            self.setWindowOpacity(opacity / 100)
        if hasattr(self, 'sound') and self.sound:
            self.sound.set_enabled(self.config.get("sound_enabled", True))
            self.sound.set_volume(self.config.get("sound_volume", 0.5))

        screen = get_screen_geometry()
        # 将窗口放在屏幕中央
        x = (screen.width() - self.pet_w) // 2
        y = (screen.height() - self.pet_h) // 2
        self.move(x, y)

        # 随机动作定时器
        self.state_timer = QTimer()
        self.state_timer.timeout.connect(self.start_random_action)
        self.state_timer.start(15000)

        # 手势检测
        self.gesture = GestureDetector()
        self.gesture.gesture_detected.connect(self.on_gesture_called)
        self.gesture.gesture_status.connect(self.on_gesture_status)
        self.gesture.start()

    def init_ui(self):
        self.resize(self.pet_w, self.pet_h)
        self.label = QLabel(self)
        self.label.setGeometry(0, 0, self.pet_w, self.pet_h)
        self.label.setAlignment(Qt.AlignCenter)

    def _on_lottie_frame(self, pixmap: QPixmap):
        """Lottie 帧更新回调"""
        # 缩放 pixmap 到窗口大小
        scaled = pixmap.scaled(self.pet_w, self.pet_h, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.label.setPixmap(scaled)

    def _on_lottie_state_changed(self, state: str):
        """Lottie 状态变化回调"""
        pass

    def load_movies(self):
        """加载 GIF 动画（备用模式）"""
        for state_name, info in STATES.items():
            gif_file = self.gif_path / info["gif"]
            if gif_file.exists():
                movie = QMovie(str(gif_file))
                movie.setScaledSize(QSize(self.pet_w, self.pet_h))
                movie.setSpeed(100)  # 统一播放速度
                movie.frameChanged.connect(lambda f, s=state_name: self.on_frame_changed(s, f))
                self.movies[state_name] = movie

    def set_state(self, state_name, track_play=False, priority="normal"):
        """设置动画状态

        Args:
            state_name: 目标状态名
            track_play: 是否跟踪播放次数
            priority: 优先级 - "normal" 会检查状态机规则并记录日志，
                      "high" 跳过状态机检查（用于手势召唤、拖拽释放等强制场景）
        """
        # ---- 状态机转换检查（仅 normal 优先级） ----
        if priority != "high" and self.current_state != state_name:
            allowed = self.state_machine.can_transition(self.current_state, state_name)
            if not allowed:
                from_sm = self.state_machine.normalize_state(self.current_state)
                to_sm = self.state_machine.normalize_state(state_name)
                print(f"[StateMachine] 无明确转换规则: {self.current_state}({from_sm}) -> {state_name}({to_sm})，仍然执行")

        # Lottie 模式
        if self.use_lottie:
            lottie_state = LOTTIE_STATES.get(state_name, state_name)
            if self.anim_manager.has_state(lottie_state):
                self.anim_manager.set_state(lottie_state)
                self.current_state = state_name
                # 同步状态机内部状态
                self.state_machine.set_state_direct(state_name)
                if track_play:
                    self._play_count = 0
                    self._is_playing_action = True
                elif state_name == "idle":
                    self._play_count = 0
                    self._is_playing_action = False
                return

        # GIF 模式（备用）
        if state_name not in self.movies:
            return
        if self.current_state == state_name and self.current_movie and self.current_movie.state() == QMovie.Running:
            return
        if self.current_movie:
            self.current_movie.stop()

        self.current_state = state_name
        self.current_movie = self.movies[state_name]
        self.label.setMovie(self.current_movie)
        self.current_movie.start()
        # 同步状态机内部状态
        self.state_machine.set_state_direct(state_name)

        if track_play:
            self._play_count = 0
            self._is_playing_action = True
        elif state_name == "idle":
            self._play_count = 0
            self._is_playing_action = False

    def _schedule_restore_idle(self, ms):
        """延迟恢复idle状态，先取消旧的定时器再启动新的，避免动画冲突"""
        self._restore_idle_timer.stop()
        self._restore_idle_timer.start(ms)

    def on_frame_changed(self, state_name, frame):
        """GIF 帧变化回调（备用模式）"""
        if not self._is_playing_action or state_name == "idle":
            return
        if state_name != self.current_state:
            return
        movie = self.movies.get(state_name)
        if not movie:
            return
        if frame == 0:
            self._play_count += 1
            if self._play_count >= self._max_plays:
                self._is_playing_action = False
                self._play_count = 0
                self.set_state("idle")

    def start_random_action(self):
        if self._right_dragging or self._is_playing_action or self._gesture_calling:
            return
        self.check_hidden()
        self.check_edge_position()  # 检查边缘位置
        if self._is_hidden:
            if self.current_state != "idle":
                self.set_state("idle")
            return
        choice = random.choice(IDLE_STATES)
        if choice != "idle":
            self.set_state(choice, track_play=True)

    # ==================== 手势召唤 ====================

    def on_gesture_called(self):
        """收到手势召唤：跑到屏幕中上方"""
        if self._gesture_calling:
            return
        self._gesture_calling = True
        self._is_playing_action = False
        self.play_sound("greeting")

        screen = get_screen_geometry()
        target_x = screen.left() + screen.width() // 2 - self.pet_w // 2
        target_y = screen.top() + 20

        self._move_target = QPoint(target_x, target_y)
        self._move_timer.start(16)  # 启动移动定时器
        self.show_chat("来了！")

        # 判断距离：靠近中间用 idle，较远用 walk
        dx = abs(target_x - self.x())
        if dx < 100:
            # 距离近，用 idle 移动
            self.set_state("idle", priority="high")
        elif target_x > self.x():
            self.set_state("running-right", priority="high")
        else:
            self.set_state("running-left", priority="high")

    def _move_step(self):
        """每帧移动一小步（60fps）"""
        if self._move_target is None:
            return

        cx, cy = self.x(), self.y()
        tx, ty = self._move_target.x(), self._move_target.y()
        dx = tx - cx
        dy = ty - cy

        # 到达判定
        if abs(dx) < 4 and abs(dy) < 4:
            self.move(tx, ty)
            self._move_target = None
            self._move_timer.stop()  # 到达目标，停止移动定时器
            self.set_state("waiting", priority="high")
            self.show_chat("等待指示...")
            self._gesture_calling = False
            return

        # 每帧移动距离
        speed = 6
        step_x = max(-speed, min(speed, dx))
        step_y = max(-speed, min(speed, dy))
        self.move(cx + step_x, cy + step_y)

    def check_edge_position(self):
        """检查是否在边缘区域，非边缘则启动 8 秒计时器"""
        if self._gesture_calling or self._right_dragging:
            return

        screen = get_screen_geometry()
        x = self.x()
        left_edge = screen.left()
        right_edge = screen.right() - self.pet_w

        # 判断是否在边缘区域
        at_left = abs(x - left_edge) < self._edge_margin
        at_right = abs(x - right_edge) < self._edge_margin

        if at_left or at_right:
            # 在边缘，停止计时
            self._edge_timer.stop()
        else:
            # 非边缘，如果计时器未启动则启动
            if not self._edge_timer.isActive():
                self._edge_timer.start(self._edge_wait_ms)

    def _move_to_nearest_edge(self):
        """移动到最近的竖向边缘，y 坐标不变"""
        if self._gesture_calling or self._right_dragging:
            return

        screen = get_screen_geometry()
        x = self.x()
        y = self.y()
        left_edge = screen.left()
        right_edge = screen.right() - self.pet_w

        # 选择最近的边缘
        if abs(x - left_edge) < abs(x - right_edge):
            target_x = left_edge
        else:
            target_x = right_edge

        self._move_target = QPoint(target_x, y)
        self._move_timer.start(16)  # 启动移动定时器
        self.show_chat("回到边上~")

        # 判断动画方向
        if target_x > x:
            self.set_state("running-right", priority="high")
        else:
            self.set_state("running-left", priority="high")

    def on_gesture_status(self, status):
        """手势检测状态（调试用）"""
        print(f"[Gesture] {status}")

    # ==================== 音效 ====================

    def play_sound(self, name):
        """播放音效（安全调用）"""
        if hasattr(self, 'sound') and self.sound:
            self.sound.play(name)

    # ==================== AI 对话 ====================

    def show_ai_reply(self, reply):
        """显示 AI 回复 - 通过 QTimer 调度回主线程确保线程安全"""
        QTimer.singleShot(0, lambda: self._do_show_ai_reply(reply) if not self._quitting else None)

    def _do_show_ai_reply(self, reply):
        """在主线程中显示 AI 回复"""
        self.show_chat(reply, 4000)
        self.set_state("idle")

    def chat_with_ai(self, user_text):
        """与 AI 对话"""
        if self.ai_chat is None:
            self.show_chat("AI模块未启用", 2000)
            return
        self.set_state("waiting")
        self.play_sound("greeting")
        self.ai_chat.chat_async(user_text, callback=self.show_ai_reply)

    # ==================== 皮肤 ====================

    def change_skin(self, skin_id):
        """切换皮肤"""
        if hasattr(self, 'skin_mgr') and self.skin_mgr:
            if self.skin_mgr.set_current_skin(skin_id):
                self.load_movies()
                self.set_state(self.current_state)
                return True
        return False

    # ==================== 配置管理 ====================

    def _load_config(self):
        """加载配置文件"""
        config_path = self.base_path / "config.json"
        default = {
            "pet_name": "超能NoNo",
            "sound_enabled": True,
            "sound_volume": 0.5,
            "current_skin": "default",
            "opacity": 100
        }
        if config_path.exists():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    default.update(loaded)
            except Exception as e:
                print(f"[Config] 加载配置失败: {e}")
        return default

    def _save_config(self):
        """保存配置文件（原子写入）"""
        try:
            atomic_json_save(self.base_path / "config.json", self.config)
        except Exception as e:
            print(f"[Config] 保存失败: {e}")

    def open_settings(self):
        """打开设置对话框"""
        if self.settings_dlg is None:
            self.settings_dlg = SettingsDialog(
                config=self.config,
                skin_manager=getattr(self, 'skin_mgr', None),
                sound_manager=getattr(self, 'sound', None),
                reminder_system=getattr(self, 'reminder_system', None),
                parent=self
            )
            self.settings_dlg.settings_changed.connect(self._on_settings_changed)
            self.settings_dlg.skin_changed.connect(self._on_skin_changed)
        self.settings_dlg.show()
        self.settings_dlg.raise_()

    def _on_settings_changed(self, new_config):
        """设置变更回调"""
        self.config.update(new_config)
        self._save_config()
        # 应用透明度
        opacity = self.config.get("opacity", 100) / 100
        self.setWindowOpacity(opacity)
        # 应用音效设置
        if hasattr(self, 'sound') and self.sound:
            self.sound.set_enabled(self.config.get("sound_enabled", True))
            self.sound.set_volume(self.config.get("sound_volume", 0.5))

    def _on_skin_changed(self, skin_id):
        """皮肤变更回调"""
        self.change_skin(skin_id)

    # ==================== 交互 ====================

    def show_chat(self, text, duration=3000):
        self.bubble.show_message(text, self.x(), self.y(), self.pet_w, self.pet_h, duration)

    def check_hidden(self):
        screen = get_screen_geometry()
        threshold_w = self.pet_w / 3
        threshold_h = self.pet_h / 3

        hidden_left   = max(0, screen.left() - self.x())
        hidden_right  = max(0, self.x() + self.pet_w - screen.right())
        hidden_top    = max(0, screen.top() - self.y())
        hidden_bottom = max(0, self.y() + self.pet_h - screen.bottom())

        is_hidden = (
            hidden_left > threshold_w or hidden_right > threshold_w or
            hidden_top > threshold_h or hidden_bottom > threshold_h
        )

        was_hidden = self._is_hidden
        self._is_hidden = is_hidden
        if was_hidden and not self._is_hidden:
            self.set_state("idle", priority="high")

    # ==================== 鼠标事件 ====================

    def mousePressEvent(self, event):
        if event.button() == Qt.RightButton:
            self._right_dragging = False
            self._press_pos = event.globalPos()
            self._right_drag_start = event.globalPos() - self.pos()
            event.accept()
        elif event.button() == Qt.LeftButton:
            self._press_pos = event.globalPos()
            event.accept()

        # 报告用户活动
        if hasattr(self, 'scene_perception'):
            self.scene_perception.report_activity("mouse_click")

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.RightButton and self._right_drag_start:
            if not self._right_dragging:
                self._right_dragging = True
                self._is_playing_action = False
                self._last_drag_pos = event.globalPos()

            curr_pos = event.globalPos()
            dx = curr_pos.x() - self._last_drag_pos.x()

            if dx > 2 and self.current_state != "running-right":
                self.set_state("running-right", priority="high")
            elif dx < -2 and self.current_state != "running-left":
                self.set_state("running-left", priority="high")

            self._last_drag_pos = curr_pos

            # 计算新位置并限制在屏幕范围内
            new_pos = event.globalPos() - self._right_drag_start
            screen = get_screen_geometry()
            # 允许桌宠部分超出屏幕，但至少保留20%在屏幕内
            min_visible = 20
            x = max(screen.left() - self.pet_w + min_visible,
                    min(new_pos.x(), screen.right() - min_visible))
            y = max(screen.top() - self.pet_h + min_visible,
                    min(new_pos.y(), screen.bottom() - min_visible))
            self.move(x, y)
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.RightButton:
            if self._right_dragging:
                self._right_dragging = False
                self.check_hidden()
                self.check_edge_position()  # 拖拽结束后检查边缘
                self.set_state("idle", priority="high")
                self.play_sound("drop")
            else:
                self.show_menu(event.globalPos())
            self._right_drag_start = None
            event.accept()
        elif event.button() == Qt.LeftButton:
            if self._press_pos:
                diff = event.globalPos() - self._press_pos
                if diff.manhattanLength() < 5:
                    self.on_click()
            self._press_pos = None
            event.accept()

    def on_click(self):
        """点击桌宠 - 增加快乐度和亲密度，获得经验"""
        # 防抖检查
        now = time.time()
        if now - self._last_click_time < self._click_cooldown:
            return
        self._last_click_time = now

        self.set_state("jumping")
        self.play_sound("click")

        # 情绪效果：快乐度+5, 亲密度+3
        if hasattr(self, 'emotion'):
            self.emotion.apply_interaction("click")

        # 成长效果：经验值+5
        if hasattr(self, 'growth'):
            self.growth.add_interaction_exp("click")

        # 成就统计
        if hasattr(self, 'achievement_system'):
            self.achievement_system.increment_stat("total_clicks")
            self.achievement_system.check_time_achievements()

        # 随机显示可爱回复
        replies = ["喵~", "嘻嘻", "好开心！", "再摸摸~", "喜欢你！"]
        self.show_chat(random.choice(replies), 1500)

        self._schedule_restore_idle(2000)

    def show_menu(self, pos):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #1e1e1e;
                border: 1px solid #40caff;
                border-radius: 6px;
                padding: 6px;
                color: #ecf6ff;
                font-size: 13px;
            }
            QMenu::item { padding: 6px 20px; border-radius: 4px; }
            QMenu::item:selected { background-color: rgba(64, 202, 255, 0.2); }
            QMenu::separator { height: 1px; background: rgba(64, 202, 255, 0.2); margin: 4px 8px; }
        """)

        chat_action = QAction("💬 对话", self)
        chat_action.triggered.connect(lambda: self.open_chat_dialog())
        menu.addAction(chat_action)

        feed_action = QAction("🍖 喂食", self)
        feed_action.triggered.connect(lambda: self._on_feed())
        menu.addAction(feed_action)

        play_action = QAction("🎾 玩耍", self)
        play_action.triggered.connect(lambda: self._on_play())
        menu.addAction(play_action)

        status_action = QAction("📊 状态", self)
        status_action.triggered.connect(lambda: self.open_status_panel())
        menu.addAction(status_action)

        menu.addSeparator()

        # 动画演示子菜单
        demo_menu = menu.addMenu("🎬 动画演示")
        for state_name, info in STATES.items():
            action = QAction(f"{info['desc']} ({state_name})", self)
            action.triggered.connect(lambda checked, s=state_name: self.set_state(s, track_play=True))
            demo_menu.addAction(action)

        menu.addSeparator()

        # 设置选项
        settings_action = QAction("⚙️ 设置", self)
        settings_action.triggered.connect(self.open_settings)
        menu.addAction(settings_action)

        menu.addSeparator()

        quit_action = QAction("退出", self)
        quit_action.triggered.connect(self.quit_app)
        menu.addAction(quit_action)

        menu.exec_(pos)

    def closeEvent(self, event):
        """关闭事件 - 最小化到托盘"""
        if hasattr(self, 'tray_icon') and self.tray_icon.isVisible():
            self.hide_to_tray()
            event.ignore()
        else:
            self.quit_app()
            event.accept()

    def quit_app(self):
        reply = QMessageBox.question(
            self, '退出', '确定要让 CodeNoNo 离开吗？',
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self._quitting = True
            # 停止所有定时器
            if hasattr(self, '_move_timer'):
                self._move_timer.stop()
            if hasattr(self, '_edge_timer'):
                self._edge_timer.stop()
            if hasattr(self, '_feed_cooldown_timer'):
                self._feed_cooldown_timer.stop()
            if hasattr(self, 'state_timer'):
                self.state_timer.stop()
            if hasattr(self, '_sync_stats_timer'):
                self._sync_stats_timer.stop()
            if hasattr(self, '_restore_idle_timer'):
                self._restore_idle_timer.stop()

            # 停止子系统定时器
            if hasattr(self, 'emotion') and hasattr(self.emotion, 'decay_timer'):
                self.emotion.decay_timer.stop()
            if hasattr(self, 'reminder_system') and hasattr(self.reminder_system, 'check_timer'):
                self.reminder_system.check_timer.stop()
            if hasattr(self, 'anim_manager') and hasattr(self.anim_manager, 'timer'):
                self.anim_manager.timer.stop()
            if hasattr(self, 'festival_system') and hasattr(self.festival_system, 'check_timer'):
                self.festival_system.check_timer.stop()
            if hasattr(self, 'random_event_system') and hasattr(self.random_event_system, 'trigger_timer'):
                self.random_event_system.trigger_timer.stop()
            if hasattr(self, 'bubble'):
                if hasattr(self.bubble, 'hide_timer'):
                    self.bubble.hide_timer.stop()
                if hasattr(self.bubble, 'fade_timer'):
                    self.bubble.fade_timer.stop()
            if hasattr(self, 'perf_optimizer') and hasattr(self.perf_optimizer, 'monitor_timer'):
                self.perf_optimizer.monitor_timer.stop()
            if hasattr(self, 'scene_perception') and hasattr(self.scene_perception, 'check_timer'):
                self.scene_perception.check_timer.stop()

            # 停止手势检测
            if hasattr(self, 'gesture'):
                self.gesture.stop()

            # 保存数据
            if hasattr(self, 'emotion'):
                self.emotion.save()
            if hasattr(self, 'growth'):
                self.growth.save()
            if hasattr(self, 'achievement_system'):
                self.achievement_system._save_data()
            if hasattr(self, 'random_event_system'):
                self.random_event_system._save_data()
            if hasattr(self, 'festival_system'):
                self.festival_system._save_data()
            if hasattr(self, 'reminder_system'):
                self.reminder_system._save_reminders()
            if hasattr(self, 'config'):
                self._save_config()

            # 释放QMovie资源
            if hasattr(self, 'movies'):
                for movie in self.movies.values():
                    movie.stop()
                self.movies.clear()

            # 隐藏托盘图标
            if hasattr(self, 'tray_icon'):
                self.tray_icon.hide()

            QApplication.quit()

    # ==================== 情绪系统 ====================

    def _on_emotion_state_changed(self, state):
        """情绪状态变化回调"""
        # 根据情绪状态切换动画
        state_animation_map = {
            "happy": "happy",
            "sad": "sad",
            "angry": "angry",
            "tired": "idle",
            "hungry": "eat",
            "loving": "happy",
            "neutral": "idle",
        }
        animation = state_animation_map.get(state, "idle")
        self.set_state(animation, priority="high")
        # 显示状态气泡
        state_messages = {
            "happy": "好开心呀！",
            "sad": "有点难过...",
            "angry": "哼！生气了！",
            "tired": "好累啊...",
            "hungry": "肚子饿了...",
            "loving": "最喜欢你了！",
            "neutral": "",
        }
        message = state_messages.get(state, "")
        if message:
            self.show_chat(message, 2000)

    def apply_emotion_effect(self, interaction_type):
        """应用情绪效果"""
        if hasattr(self, 'emotion'):
            self.emotion.apply_interaction(interaction_type)

    def _on_level_up(self, level, reward):
        """升级回调"""
        self.show_chat(f"升级了！现在是 Lv.{level}", 3000)
        self.play_sound("happy")
        # 显示奖励信息
        if reward and "message" in reward:
            QTimer.singleShot(3500, lambda: self.show_chat(reward["message"], 3000) if not self._quitting else None)

    def _on_exp_gained(self, amount, reason):
        """获得经验值回调 - 更新成就系统中的等级统计"""
        # 同步等级到成就系统
        if hasattr(self, 'achievement_system') and hasattr(self, 'growth'):
            self.achievement_system.update_stats(level=self.growth.get_level())

    def open_chat_dialog(self):
        """打开对话窗口"""
        if self.chat_dialog is None:
            self.chat_dialog = ChatDialog(
                ai_chat=self.ai_chat,
                ai_brain=self.ai_brain,
                emotion_system=self.emotion,
                parent=self
            )
            self.chat_dialog.message_sent.connect(self._on_chat_message)
            self.chat_dialog.dialog_closed.connect(self._on_chat_closed)
        self.chat_dialog.show()
        self.chat_dialog.raise_()
        self.chat_dialog.activateWindow()

    def _on_chat_message(self, message):
        """收到对话消息 - 影响情绪和成长系统"""
        # 应用情绪效果（快乐度+5, 亲密度+10, 精力-3）
        self.apply_emotion_effect("talk")

        # 添加对话经验值（+20）
        if hasattr(self, 'growth'):
            self.growth.add_interaction_exp("talk")

        # 更新成就统计
        if hasattr(self, 'achievement_system'):
            self.achievement_system.increment_stat("total_talks")
            self.achievement_system.check_time_achievements()

        # 切换到等待动画表示在思考
        self.set_state("waiting")

    def _on_chat_closed(self):
        """对话窗口关闭 - 恢复idle状态"""
        self.set_state("idle")

    def open_status_panel(self):
        """打开状态面板"""
        if self.status_panel is None:
            self.status_panel = StatusPanel(
                emotion_system=self.emotion,
                growth_system=self.growth,
                achievement_system=getattr(self, 'achievement_system', None),
                config=self.config,
                state_ref=lambda: self.current_state,
                parent=self
            )
            self.status_panel.panel_closed.connect(self._on_status_panel_closed)
        self.status_panel.show()
        self.status_panel.raise_()
        self.status_panel.activateWindow()

    def _on_status_panel_closed(self):
        """状态面板关闭"""
        pass

    def _on_user_emotion_detected(self, emotion):
        """检测到用户情感"""
        # 根据用户情感调整宠物行为
        if emotion == "negative":
            # 用户心情不好，给予安慰
            self.apply_emotion_effect("talk")
        elif emotion == "positive":
            # 用户心情好，一起开心
            self.apply_emotion_effect("pet")

    def _on_reminder_triggered(self, reminder_data):
        """提醒触发回调"""
        # 显示提醒消息
        message = reminder_data.get("message", "")
        icon = reminder_data.get("icon", "⏰")
        self.show_chat(f"{icon} {message}", 5000)

        # 播放提醒音效
        if reminder_data.get("sound", True):
            self.play_sound("greeting")

        # 切换到提醒动画
        self.set_state("waving", priority="high")
        self._schedule_restore_idle(3000)

    def _on_achievement_unlocked(self, achievement_data):
        """成就解锁回调"""
        name = achievement_data.get("name", "")
        icon = achievement_data.get("icon", "🏆")
        self.show_chat(f"{icon} 解锁成就: {name}！", 4000)
        self.play_sound("happy")
        self.set_state("happy", priority="high")
        self._schedule_restore_idle(3000)

    def _on_festival_detected(self, festival_data):
        """节日检测回调"""
        name = festival_data.get("name", "")
        icon = festival_data.get("icon", "🎉")
        message = festival_data.get("message", f"{icon} {name}快乐！")
        self.show_chat(message, 5000)
        self.play_sound("happy")
        self.set_state("happy", priority="high")
        self._schedule_restore_idle(3000)

    def _on_festival_reward(self, reward_data):
        """节日奖励回调"""
        rewards = reward_data.get("rewards", {})
        exp = rewards.get("exp", 0)

        if exp > 0 and hasattr(self, 'growth'):
            self.growth.add_exp(exp, "festival")

        self.show_chat(f"🎁 获得节日奖励！", 3000)

    def _sync_stats_to_random_event(self):
        """同步数据到随机事件系统"""
        if not hasattr(self, 'random_event_system'):
            return
        stats = {}
        # 从情绪系统获取数据
        if hasattr(self, 'emotion'):
            emotion_values = self.emotion.get_all_values()
            stats.update(emotion_values)
        # 从成长系统获取数据
        if hasattr(self, 'growth'):
            growth_stats = self.growth.get_stats()
            stats.update(growth_stats)
            stats["level"] = self.growth.get_level()
        # 更新随机事件系统的stats
        if stats:
            self.random_event_system.update_stats(**stats)

    def _on_random_event(self, event_data):
        """随机事件回调"""
        icon = event_data.get("icon", "✨")
        description = event_data.get("description", "")
        category = event_data.get("category", "neutral")
        effects = event_data.get("effects", {})

        # 显示事件消息
        self.show_chat(f"{icon} {description}", 4000)

        # 应用效果
        if hasattr(self, 'emotion'):
            for dim in ("happiness", "energy", "hunger", "affection"):
                if dim in effects:
                    self.emotion.set_value(dim,
                                           self.emotion.get_value(dim) + effects[dim])
        if "exp" in effects and hasattr(self, 'growth'):
            self.growth.add_exp(effects["exp"], "event")

        # 根据事件类型播放不同动画和音效
        if category == "positive":
            self.play_sound("happy")
            self.set_state("happy", priority="high")
        elif category == "negative":
            self.play_sound("sad")
            self.set_state("sad", priority="high")
        else:
            self.set_state("idle", priority="high")

        self._schedule_restore_idle(3000)

    def _on_user_state_changed(self, state):
        """用户状态变化回调"""
        if state == "away":
            # 用户离开，显示想念消息
            QTimer.singleShot(5000, lambda: self.show_chat("你去哪里了？我好想你~", 3000) if not self._quitting else None)
        elif state == "idle":
            # 用户空闲，可以主动说话
            message = self.scene_perception.get_status_message()
            if message:
                QTimer.singleShot(10000, lambda: self.show_chat(message, 3000) if not self._quitting else None)

    def _on_time_context_changed(self, context):
        """时间上下文变化回调"""
        # 可以根据时间切换不同的行为模式
        pass

    def _on_memory_warning(self, memory_mb):
        """内存警告回调"""
        # 可以显示警告或自动优化
        print(f"[Performance] 内存警告: {memory_mb:.1f}MB")

    def _on_optimization_done(self, message):
        """优化完成回调"""
        print(f"[Performance] {message}")

    def setup_system_tray(self):
        """设置系统托盘"""
        # 检查系统托盘是否可用
        if not QSystemTrayIcon.isSystemTrayAvailable():
            print("[Tray] 系统托盘不可用")
            return

        # 创建托盘图标
        self.tray_icon = QSystemTrayIcon(self)

        # 尝试加载图标
        icon_path = self.base_path / "assets" / "images" / "idle.gif"
        if icon_path.exists():
            # 从GIF创建图标
            movie = QMovie(str(icon_path))
            movie.jumpToFrame(0)
            pixmap = movie.currentPixmap()
            icon = QIcon(pixmap)
        else:
            # 使用默认图标
            icon = self.style().standardIcon(QApplication.style().SP_ComputerIcon)

        self.tray_icon.setIcon(icon)
        self.tray_icon.setToolTip("超能NoNo桌宠")

        # 创建托盘菜单
        tray_menu = QMenu()

        show_action = QAction("显示桌宠", self)
        show_action.triggered.connect(self.show_from_tray)
        tray_menu.addAction(show_action)

        tray_menu.addSeparator()

        chat_action = QAction("💬 对话", self)
        chat_action.triggered.connect(self.open_chat_dialog)
        tray_menu.addAction(chat_action)

        feed_action = QAction("🍖 喂食", self)
        feed_action.triggered.connect(self._on_feed)
        tray_menu.addAction(feed_action)

        play_action = QAction("🎾 玩耍", self)
        play_action.triggered.connect(self._on_play)
        tray_menu.addAction(play_action)

        tray_menu.addSeparator()

        status_action = QAction("📊 状态", self)
        status_action.triggered.connect(self.open_status_panel)
        tray_menu.addAction(status_action)

        settings_action = QAction("⚙️ 设置", self)
        settings_action.triggered.connect(self.open_settings)
        tray_menu.addAction(settings_action)

        tray_menu.addSeparator()

        quit_action = QAction("退出", self)
        quit_action.triggered.connect(self.quit_app)
        tray_menu.addAction(quit_action)

        self.tray_icon.setContextMenu(tray_menu)

        # 连接信号
        self.tray_icon.activated.connect(self.on_tray_icon_activated)

        # 显示托盘图标
        self.tray_icon.show()

    def on_tray_icon_activated(self, reason):
        """托盘图标被点击"""
        if reason == QSystemTrayIcon.DoubleClick:
            self.show_from_tray()
        elif reason == QSystemTrayIcon.Trigger:
            # 单击显示/隐藏
            if self.isVisible():
                self.hide()
            else:
                self.show_from_tray()

    def show_from_tray(self):
        """从托盘显示"""
        self.show()
        self.raise_()
        self.activateWindow()

    def hide_to_tray(self):
        """隐藏到托盘"""
        self.hide()
        self.tray_icon.showMessage(
            "超能NoNo",
            "桌宠已最小化到系统托盘",
            QSystemTrayIcon.Information,
            2000
        )

    def show_tray_notification(self, title, message, duration=2000):
        """显示托盘通知"""
        if hasattr(self, 'tray_icon'):
            self.tray_icon.showMessage(
                title,
                message,
                QSystemTrayIcon.Information,
                duration
            )

    def _on_feed_cooldown_end(self):
        """喂食冷却结束"""
        self._feed_cooldown_active = False

    def _on_feed(self):
        """喂食操作 - 随机食物、饱食度恢复、详细反馈、冷却限制"""
        # 冷却检查：10秒内不能重复喂食
        if self._feed_cooldown_active:
            self.show_chat("还在消化中~ 等一会儿再喂吧", 2000)
            return

        # 饱食度检查：已经很饱了不再喂
        hunger_now = self.emotion.get_value("hunger") if hasattr(self, 'emotion') else 0
        if hunger_now >= 90:
            self.show_chat("已经很饱了~ 吃不下了", 2500)
            self.set_state("happy")
            self._schedule_restore_idle(2000)
            return

        # 随机选择食物
        food = random.choice(FEED_FOODS)
        food_emoji = food["emoji"]
        food_name = food["name"]

        # 播放 eat 动画和音效
        self.set_state("eat")
        self.play_sound("feed")

        # 记录喂食前的四维情绪值
        happiness_before = self.emotion.get_value("happiness") if hasattr(self, 'emotion') else 0
        energy_before = self.emotion.get_value("energy") if hasattr(self, 'emotion') else 0
        hunger_before = self.emotion.get_value("hunger") if hasattr(self, 'emotion') else 0
        affection_before = self.emotion.get_value("affection") if hasattr(self, 'emotion') else 0

        # 应用情绪效果（饱食度+30, 心情+5, 精力+5）
        self.apply_emotion_effect("feed")

        # 额外增加少量亲密度（喂食也是一种关爱）
        if hasattr(self, 'emotion'):
            self.emotion.set_value("affection", self.emotion.get_value("affection") + 2)

        # 记录喂食后的四维情绪值
        happiness_after = self.emotion.get_value("happiness") if hasattr(self, 'emotion') else 0
        energy_after = self.emotion.get_value("energy") if hasattr(self, 'emotion') else 0
        hunger_after = self.emotion.get_value("hunger") if hasattr(self, 'emotion') else 0
        affection_after = self.emotion.get_value("affection") if hasattr(self, 'emotion') else 0

        # 计算实际变化量（受上限100约束）
        hunger_gained = max(0, int(hunger_after - hunger_before))
        happiness_gained = max(0, int(happiness_after - happiness_before))
        energy_gained = max(0, int(energy_after - energy_before))
        affection_gained = max(0, int(affection_after - affection_before))

        # 构建详细效果提示
        effects_parts = []
        if hunger_gained > 0:
            effects_parts.append(f"饱食+{hunger_gained}")
        if happiness_gained > 0:
            effects_parts.append(f"心情+{happiness_gained}")
        if energy_gained > 0:
            effects_parts.append(f"体力+{energy_gained}")
        if affection_gained > 0:
            effects_parts.append(f"亲密+{affection_gained}")
        effect_text = ", ".join(effects_parts) if effects_parts else "满足！"

        # 显示食物名称 + 详细效果气泡
        self.show_chat(f"{food_emoji} {food_name}好好吃！{effect_text}", 3000)

        # 启动10秒冷却
        self._feed_cooldown_active = True
        self._feed_cooldown_timer.start(10000)

        # 奖励经验
        if hasattr(self, 'growth'):
            self.growth.add_interaction_exp("feed")

        # 更新成就统计
        if hasattr(self, 'achievement_system'):
            self.achievement_system.increment_stat("total_feeds")
            self.achievement_system.check_time_achievements()

        self._schedule_restore_idle(3000)

    def _on_play(self):
        """玩耍操作 - 提升快乐度和亲密度、消耗精力、奖励经验"""

        # 玩耍冷却检查（15秒内不能重复玩耍）
        now = time.time()
        elapsed = now - self._last_play_time
        if elapsed < self._play_cooldown:
            remaining = int(self._play_cooldown - elapsed)
            self.show_chat(f"刚玩过呢，休息{remaining}秒再说~", 2000)
            return

        # 体力不足检查
        energy = self.emotion.get_value("energy") if hasattr(self, 'emotion') else 100
        if energy < 20:
            self.show_chat("太累了，需要休息~", 2500)
            self.set_state("sad")
            self._schedule_restore_idle(2500)
            return

        # 心情已经很高检查
        happiness = self.emotion.get_value("happiness") if hasattr(self, 'emotion') else 50
        if happiness >= 90:
            self.show_chat("已经很开心啦~", 2500)
            self.set_state("happy")
            self._schedule_restore_idle(2500)
            return

        # 更新冷却时间
        self._last_play_time = now

        # 播放玩耍动画
        self.set_state("play")
        self.play_sound("play")

        # 随机选择玩耍方式
        play_types = [
            ("球球", "🎾"),
            ("飞盘", "🥏"),
            ("逗猫棒", "🪶"),
        ]
        play_name, play_emoji = random.choice(play_types)

        # 记录玩耍前的情绪值
        happiness_before = self.emotion.get_value("happiness") if hasattr(self, 'emotion') else 0
        affection_before = self.emotion.get_value("affection") if hasattr(self, 'emotion') else 0
        energy_before = self.emotion.get_value("energy") if hasattr(self, 'emotion') else 0
        hunger_before = self.emotion.get_value("hunger") if hasattr(self, 'emotion') else 0

        # 应用情绪效果（快乐度+15, 亲密度+10, 精力-20, 饱食度-8）
        self.apply_emotion_effect("play")

        # 计算实际变化量（受上限/下限约束）
        happiness_after = self.emotion.get_value("happiness") if hasattr(self, 'emotion') else 0
        affection_after = self.emotion.get_value("affection") if hasattr(self, 'emotion') else 0
        energy_after = self.emotion.get_value("energy") if hasattr(self, 'emotion') else 0
        hunger_after = self.emotion.get_value("hunger") if hasattr(self, 'emotion') else 0
        happiness_gained = max(0, int(happiness_after - happiness_before))
        affection_gained = max(0, int(affection_after - affection_before))
        energy_used = max(0, int(energy_before - energy_after))
        hunger_used = max(0, int(hunger_before - hunger_after))

        # 构建详细效果提示
        effects_parts = []
        if happiness_gained > 0:
            effects_parts.append(f"心情+{happiness_gained}")
        if energy_used > 0:
            effects_parts.append(f"体力-{energy_used}")
        if hunger_used > 0:
            effects_parts.append(f"饥饿+{hunger_used}")
        if affection_gained > 0:
            effects_parts.append(f"亲密+{affection_gained}")
        effect_text = ", ".join(effects_parts) if effects_parts else "好开心！"

        # 显示玩耍方式和详细效果气泡
        self.show_chat(f"{play_emoji} {play_name}！{effect_text}", 3000)

        # 奖励经验
        if hasattr(self, 'growth'):
            self.growth.add_interaction_exp("play")

        # 更新成就统计
        if hasattr(self, 'achievement_system'):
            self.achievement_system.increment_stat("total_plays")
            self.achievement_system.check_time_achievements()

        self._schedule_restore_idle(3000)

    # ==================== 鼠标悬停 ====================

    def enterEvent(self, event):
        """鼠标进入"""
        self.setCursor(Qt.PointingHandCursor)

    def leaveEvent(self, event):
        """鼠标离开"""
        self.setCursor(Qt.ArrowCursor)
        # 清理拖拽状态，避免鼠标离开窗口后状态卡住
        if self._right_dragging:
            self._right_dragging = False
            self._right_drag_start = None
            self.set_state("idle")


def kill_old_instance():
    """查找并关闭旧的CodeNoNo进程（仅通过窗口标题匹配）"""
    try:
        # 获取当前进程ID
        current_pid = os.getpid()

        # 通过wmic查找包含CodeNoNo的python进程（更精确）
        result = subprocess.run(
            ['wmic', 'process', 'where',
             f"(Name='python.exe' AND CommandLine LIKE '%main.py%' AND ProcessId!={current_pid})",
             'get', 'ProcessId', '/format:csv'],
            capture_output=True, text=True, creationflags=subprocess.CREATE_NO_WINDOW
        )

        killed = False
        for line in result.stdout.strip().split('\n'):
            if not line.strip() or 'Node' in line:
                continue
            parts = line.split(',')
            if len(parts) >= 2:
                try:
                    pid = int(parts[-1].strip())
                    if pid != current_pid and pid > 0:
                        subprocess.run(
                            ['taskkill', '/F', '/PID', str(pid)],
                            capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW
                        )
                        killed = True
                except (ValueError, IndexError):
                    continue

        if killed:
            time.sleep(0.5)

        return killed
    except Exception as e:
        print(f"关闭旧实例失败: {e}")
        return False


def main():
    # 先关闭可能存在的旧实例
    kill_old_instance()

    app = QApplication(sys.argv)
    app.setApplicationName("CodeNoNo")

    pet = CodeNoNo()
    pet.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
