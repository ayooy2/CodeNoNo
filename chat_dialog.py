"""
对话窗口模块
提供用户与桌宠对话的完整聊天界面
包含消息气泡、心情状态回复、打字机效果、在线时长显示
"""

import json
import random
import time
from pathlib import Path
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLineEdit,
                             QPushButton, QLabel, QFrame, QScrollArea,
                             QWidget, QGraphicsDropShadowEffect)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer, QSize, QPropertyAnimation, QEasingCurve
from PyQt5.QtGui import QFont, QColor, QPainter, QPainterPath, QPen, QBrush


# ==================== 消息气泡组件 ====================

class MessageBubble(QWidget):
    """单条消息气泡"""

    def __init__(self, text, is_user=True, parent=None):
        super().__init__(parent)
        self._text = text
        self._is_user = is_user
        self._display_text = ""  # 用于打字机效果的当前显示文本
        self._full_text = text
        self._typewriter_active = False
        self._char_index = 0

        # 打字机定时器
        self._typewriter_timer = QTimer()
        self._typewriter_timer.timeout.connect(self._typewriter_tick)

        # 气泡颜色
        if is_user:
            self._bg_color = QColor(64, 202, 255, 220)       # 蓝色
            self._border_color = QColor(64, 202, 255, 100)
            self._text_color = QColor(255, 255, 255)
            self._name_color = QColor(200, 235, 255)
        else:
            self._bg_color = QColor(45, 45, 45, 240)          # 深灰
            self._border_color = QColor(80, 80, 80, 150)
            self._text_color = QColor(236, 246, 255)
            self._name_color = QColor(255, 107, 157)           # 粉色

        self._update_size()

    def _update_size(self):
        """根据文本内容更新气泡尺寸"""
        font = QFont("Microsoft YaHei", 11)
        fm = self.fontMetrics()
        # 使用 QFontMetrics 计算文本宽度
        from PyQt5.QtGui import QFontMetrics
        metrics = QFontMetrics(font)
        max_bubble_width = 260
        text_width = metrics.horizontalAdvance(self._text)
        if text_width > max_bubble_width - 30:
            # 多行文本
            lines = self._wrap_text(self._text, max_bubble_width - 30, metrics)
            text_height = len(lines) * (metrics.height() + 4)
            bubble_width = max_bubble_width
        else:
            text_height = metrics.height()
            bubble_width = text_width + 30
            lines = [self._text]

        bubble_width = max(80, bubble_width)
        bubble_height = text_height + 24  # 上下各留 12px 边距
        self._lines = lines
        self.setFixedSize(int(bubble_width), int(bubble_height))

    def _wrap_text(self, text, max_width, metrics):
        """将文本按宽度换行"""
        lines = []
        current_line = ""
        for char in text:
            test_line = current_line + char
            if metrics.horizontalAdvance(test_line) > max_width:
                if current_line:
                    lines.append(current_line)
                current_line = char
            else:
                current_line = test_line
        if current_line:
            lines.append(current_line)
        return lines

    def start_typewriter(self, speed=40):
        """启动打字机效果"""
        self._typewriter_active = True
        self._char_index = 0
        self._display_text = ""
        self._typewriter_timer.start(speed)

    def _typewriter_tick(self):
        """打字机效果单步"""
        if self._char_index < len(self._full_text):
            self._display_text += self._full_text[self._char_index]
            self._char_index += 1
            self.update()
        else:
            self._typewriter_timer.stop()
            self._typewriter_active = False

    def is_typing(self):
        """是否正在打字"""
        return self._typewriter_active

    def finish_typing(self):
        """立即完成打字"""
        self._typewriter_timer.stop()
        self._typewriter_active = False
        self._display_text = self._full_text
        self.update()

    def paintEvent(self, event):
        """绘制气泡"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w, h = self.width(), self.height()

        # 绘制气泡背景
        path = QPainterPath()
        radius = 12
        if self._is_user:
            # 用户气泡：右上角小角
            path.moveTo(radius, 0)
            path.lineTo(w - radius, 0)
            path.arcTo(w - 2 * radius, 0, 2 * radius, 2 * radius, 90, -90)
            path.lineTo(w, h - radius)
            path.arcTo(w - 2 * radius, h - 2 * radius, 2 * radius, 2 * radius, 0, -90)
            path.lineTo(radius, h)
            path.arcTo(0, h - 2 * radius, 2 * radius, 2 * radius, 270, -90)
            path.lineTo(0, radius)
            path.arcTo(0, 0, 2 * radius, 2 * radius, 180, -90)
        else:
            # 宠物气泡：左上角小角
            path.moveTo(radius, 0)
            path.lineTo(w - radius, 0)
            path.arcTo(w - 2 * radius, 0, 2 * radius, 2 * radius, 90, -90)
            path.lineTo(w, h - radius)
            path.arcTo(w - 2 * radius, h - 2 * radius, 2 * radius, 2 * radius, 0, -90)
            path.lineTo(radius, h)
            path.arcTo(0, h - 2 * radius, 2 * radius, 2 * radius, 270, -90)
            path.lineTo(0, radius)
            path.arcTo(0, 0, 2 * radius, 2 * radius, 180, -90)

        # 填充背景
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(self._bg_color))
        painter.drawPath(path)

        # 边框
        painter.setPen(QPen(self._border_color, 1))
        painter.setBrush(Qt.NoBrush)
        painter.drawPath(path)

        # 绘制名称标签
        name_font = QFont("Microsoft YaHei", 9)
        painter.setFont(name_font)
        painter.setPen(self._name_color)
        if self._is_user:
            painter.drawText(12, 4, w - 24, 16, Qt.AlignRight | Qt.AlignVCenter, "你")
        else:
            painter.drawText(12, 4, w - 24, 16, Qt.AlignLeft | Qt.AlignVCenter, "NoNo")

        # 绘制消息文本
        text_font = QFont("Microsoft YaHei", 11)
        painter.setFont(text_font)
        painter.setPen(self._text_color)

        display = self._display_text if self._typewriter_active else self._full_text
        from PyQt5.QtGui import QFontMetrics
        metrics = QFontMetrics(text_font)
        lines = self._wrap_text(display, w - 30, metrics)

        y_offset = 22
        for line in lines:
            if self._is_user:
                painter.drawText(12, y_offset, w - 24, metrics.height() + 2,
                                Qt.AlignRight | Qt.AlignVCenter, line)
            else:
                painter.drawText(12, y_offset, w - 24, metrics.height() + 2,
                                Qt.AlignLeft | Qt.AlignVCenter, line)
            y_offset += metrics.height() + 4

        # 打字机光标
        if self._typewriter_active and self._char_index % 2 == 0:
            cursor_x = 12 + metrics.horizontalAdvance(display.split('\n')[-1] if display else "")
            if not self._is_user:
                cursor_x = 12 + metrics.horizontalAdvance(lines[-1] if lines else "")
            painter.setPen(QPen(self._text_color, 2))
            painter.drawLine(int(cursor_x), int(y_offset - metrics.height() - 2),
                           int(cursor_x), int(y_offset - 2))

        painter.end()


class MessageItem(QWidget):
    """消息条目（包含头像和气泡）"""

    def __init__(self, text, is_user=True, parent=None):
        super().__init__(parent)
        self.bubble = MessageBubble(text, is_user, self)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(8)

        # 头像
        avatar = QLabel()
        avatar.setFixedSize(36, 36)
        avatar.setAlignment(Qt.AlignCenter)
        avatar.setStyleSheet("""
            QLabel {
                border-radius: 18px;
                font-size: 18px;
                font-weight: bold;
            }
        """)

        if is_user:
            avatar.setText("👤")
            avatar.setStyleSheet("""
                QLabel {
                    background-color: rgba(64, 202, 255, 0.3);
                    border: 2px solid rgba(64, 202, 255, 0.6);
                    border-radius: 18px;
                    font-size: 16px;
                }
            """)
            layout.addStretch()
            layout.addWidget(self.bubble)
            layout.addWidget(avatar)
        else:
            avatar.setText("🐱")
            avatar.setStyleSheet("""
                QLabel {
                    background-color: rgba(255, 107, 157, 0.3);
                    border: 2px solid rgba(255, 107, 157, 0.6);
                    border-radius: 18px;
                    font-size: 16px;
                }
            """)
            layout.addWidget(avatar)
            layout.addWidget(self.bubble)
            layout.addStretch()

    def start_typewriter(self, speed=40):
        """启动打字机效果"""
        self.bubble.start_typewriter(speed)

    def is_typing(self):
        return self.bubble.is_typing()

    def finish_typing(self):
        self.bubble.finish_typing()


class SystemMessage(QWidget):
    """系统消息（居中显示）"""

    def __init__(self, text, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 6, 20, 6)

        label = QLabel(text)
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet("""
            QLabel {
                color: #888;
                font-size: 11px;
                font-style: italic;
                background-color: rgba(255, 255, 255, 0.05);
                border-radius: 8px;
                padding: 4px 12px;
            }
        """)
        layout.addWidget(label)


# ==================== 主对话窗口 ====================

class ChatDialog(QDialog):
    """对话窗口 - 完整聊天界面"""

    # 信号
    message_sent = pyqtSignal(str)    # 发送消息信号
    dialog_closed = pyqtSignal()      # 窗口关闭信号
    emotion_feedback = pyqtSignal(str)  # 情绪反馈信号

    # 心情状态回复库
    MOOD_REPLIES = {
        "happy": {
            "greeting": ["好开心呀！你来啦~", "嘻嘻，今天心情超好！", "见到你太开心啦！"],
            "how_are_you": ["超级棒！快乐值爆表了！", "今天是美好的一天！", "开心得想跳舞！"],
            "what_to_eat": ["想吃甜甜的东西！心情好就爱吃甜食~", "什么都想吃！开心什么都好吃！"],
            "default": ["嘻嘻~", "好开心！", "喵~太棒了！", "继续继续！", "喜欢你！"],
        },
        "sad": {
            "greeting": ["你来了...我有点难过...", "嗯...心情不太好...", "你能来陪我真好..."],
            "how_are_you": ["有点伤心...能陪陪我吗？", "不太开心...需要安慰...", "难过中...抱抱我好不好？"],
            "what_to_eat": ["没什么胃口...但是谢谢你问...", "随便什么都行...不想挑..."],
            "default": ["呜呜...", "有点难过...", "能安慰我一下吗...", "需要你的抱抱...", "还好...有你在..."],
        },
        "angry": {
            "greeting": ["哼！别惹我！", "哦...你来了啊...", "我现在有点生气！"],
            "how_are_you": ["不好！生气中！", "哼，别问了！", "气鼓鼓的！"],
            "what_to_eat": ["不想吃！生气！", "...好吧，来点好吃的也许能哄好我", "哼，除非请我吃大餐！"],
            "default": ["哼！", "生气！", "不理你了！", "除非你道歉！", "哼哼哼！"],
        },
        "tired": {
            "greeting": ["哈~好困...", "来了啊...我好累...", "好想休息..."],
            "how_are_you": ["好累啊...想睡觉...", "精力不足...需要充电...", "困死了...zzZ"],
            "what_to_eat": ["来杯咖啡？...好困...", "吃点东西补充体力...", "什么都行...快一点..."],
            "default": ["好累...", "想休息...", "哈~", "困了...", "能让我休息一下吗..."],
        },
        "hungry": {
            "greeting": ["肚子好饿！你来了！", "终于来了！有没有吃的？", "饿饿饿！"],
            "how_are_you": ["好饿好饿！先喂我！", "别的先不说，先吃东西！", "肚子咕咕叫了~"],
            "what_to_eat": ["什么都想吃！快喂我！", "肉肉！我要吃肉！", "好吃的好吃的！", "什么都行，快点！"],
            "default": ["好饿...", "有吃的吗？", "肚子叫了~", "想吃东西！", "快喂我嘛~"],
        },
        "loving": {
            "greeting": ["最喜欢你了！", "你来啦~好想你！", "见到你心都化了~"],
            "how_are_you": ["超级好！因为有你在！", "幸福得冒泡~", "满满的都是爱！"],
            "what_to_eat": ["和你一起吃什么都好！", "你喂我的都是最好吃的~", "想和你分享~"],
            "default": ["爱你！", "最喜欢你了！", "喵~", "好幸福！", "你是最好的！"],
        },
        "neutral": {
            "greeting": ["你好呀！", "嗨~你来啦！", "见到你真好~"],
            "how_are_you": ["还不错呢~", "挺好的，你呢？", "一切正常！", "平静而美好~"],
            "what_to_eat": ["嗯...想吃点什么呢？", "随便什么都好~", "你推荐一下？"],
            "default": ["嗯嗯~", "我在听~", "然后呢？", "这样啊~", "我知道啦~", "好的~", "喵~"],
        },
    }

    # 关键词匹配规则（关键词 -> 意图）
    KEYWORD_INTENTS = {
        "你好": "greeting",
        "嗨": "greeting",
        "hi": "greeting",
        "hello": "greeting",
        "怎么样": "how_are_you",
        "还好吗": "how_are_you",
        "今天": "how_are_you",
        "心情": "how_are_you",
        "吃什么": "what_to_eat",
        "饿": "what_to_eat",
        "食物": "what_to_eat",
        "零食": "what_to_eat",
    }

    def __init__(self, ai_chat=None, ai_brain=None, emotion_system=None, parent=None):
        super().__init__(parent)

        self.ai_chat = ai_chat
        self.ai_brain = ai_brain
        self.emotion_system = emotion_system
        self.chat_history = []
        self.max_history = 50

        # 在线时长追踪
        self._start_time = time.time()
        self._online_timer = QTimer()
        self._online_timer.timeout.connect(self._update_online_time)
        self._online_timer.start(1000)  # 每秒更新

        # 当前正在打字的消息
        self._typing_item = None

        # 窗口设置
        self.setWindowTitle("和NoNo说话")
        self.setMinimumSize(420, 560)
        self.resize(420, 560)
        self.setWindowFlags(Qt.Dialog | Qt.WindowStaysOnTopHint | Qt.Tool)

        self.init_ui()

        # 添加欢迎消息
        self._add_welcome_message()

    def init_ui(self):
        """初始化界面"""
        self.setStyleSheet("""
            QDialog {
                background-color: #1a1a1a;
                color: #ecf6ff;
            }
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # ===== 顶部标题栏 =====
        header = QFrame()
        header.setFixedHeight(56)
        header.setStyleSheet("""
            QFrame {
                background-color: #222;
                border-bottom: 1px solid rgba(64, 202, 255, 0.2);
            }
        """)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(16, 0, 16, 0)

        # 宠物名称和状态
        title_col = QVBoxLayout()
        title_col.setSpacing(2)

        title_label = QLabel("🐱 超能NoNo")
        title_label.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: bold;
                color: #ecf6ff;
            }
        """)
        title_col.addWidget(title_label)

        self._mood_label = QLabel("心情：平静")
        self._mood_label.setStyleSheet("""
            QLabel {
                font-size: 11px;
                color: #888;
            }
        """)
        title_col.addWidget(self._mood_label)

        header_layout.addLayout(title_col)
        header_layout.addStretch()

        # 在线时长
        self._online_label = QLabel("在线：00:00:00")
        self._online_label.setStyleSheet("""
            QLabel {
                font-size: 12px;
                color: #40caff;
                background-color: rgba(64, 202, 255, 0.1);
                border: 1px solid rgba(64, 202, 255, 0.3);
                border-radius: 10px;
                padding: 3px 10px;
            }
        """)
        header_layout.addWidget(self._online_label)

        main_layout.addWidget(header)

        # ===== 聊天消息区域 =====
        self._scroll_area = QScrollArea()
        self._scroll_area.setWidgetResizable(True)
        self._scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self._scroll_area.setStyleSheet("""
            QScrollArea {
                background-color: #1a1a1a;
                border: none;
            }
            QScrollBar:vertical {
                background-color: #1a1a1a;
                width: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background-color: #444;
                border-radius: 4px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #555;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0;
            }
        """)

        self._messages_widget = QWidget()
        self._messages_widget.setStyleSheet("background-color: #1a1a1a;")
        self._messages_layout = QVBoxLayout(self._messages_widget)
        self._messages_layout.setSpacing(4)
        self._messages_layout.setContentsMargins(8, 8, 8, 8)
        self._messages_layout.addStretch()

        self._scroll_area.setWidget(self._messages_widget)
        main_layout.addWidget(self._scroll_area, 1)

        # ===== 快捷回复按钮 =====
        quick_frame = QFrame()
        quick_frame.setStyleSheet("""
            QFrame {
                background-color: #1e1e1e;
                border-top: 1px solid rgba(64, 202, 255, 0.15);
            }
        """)
        quick_layout = QHBoxLayout(quick_frame)
        quick_layout.setContentsMargins(12, 8, 12, 8)
        quick_layout.setSpacing(8)

        quick_replies = [
            ("👋 你好", "你好呀！"),
            ("😊 今天怎么样", "今天怎么样？"),
            ("🍕 想吃什么", "想吃什么？"),
        ]
        for label, text in quick_replies:
            btn = QPushButton(label)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #333;
                    color: #d4d4d4;
                    border: 1px solid #555;
                    border-radius: 14px;
                    padding: 6px 14px;
                    font-size: 12px;
                }
                QPushButton:hover {
                    background-color: #444;
                    border-color: #40caff;
                    color: #40caff;
                }
                QPushButton:pressed {
                    background-color: #40caff;
                    color: white;
                }
            """)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda checked, t=text: self._send_quick_reply(t))
            quick_layout.addWidget(btn)

        main_layout.addWidget(quick_frame)

        # ===== 输入区域 =====
        input_frame = QFrame()
        input_frame.setStyleSheet("""
            QFrame {
                background-color: #222;
                border-top: 1px solid rgba(64, 202, 255, 0.15);
            }
        """)
        input_layout = QHBoxLayout(input_frame)
        input_layout.setContentsMargins(12, 10, 12, 10)
        input_layout.setSpacing(10)

        self._input_field = QLineEdit()
        self._input_field.setPlaceholderText("输入你想说的话...")
        self._input_field.setStyleSheet("""
            QLineEdit {
                background-color: #2d2d2d;
                color: #ecf6ff;
                border: 1px solid rgba(64, 202, 255, 0.3);
                border-radius: 18px;
                padding: 10px 16px;
                font-size: 14px;
                font-family: "Microsoft YaHei", sans-serif;
            }
            QLineEdit:focus {
                border: 1px solid #40caff;
                background-color: #333;
            }
        """)
        self._input_field.returnPressed.connect(self._send_message)
        input_layout.addWidget(self._input_field)

        self._send_btn = QPushButton("发送")
        self._send_btn.setFixedSize(60, 38)
        self._send_btn.setStyleSheet("""
            QPushButton {
                background-color: #40caff;
                color: white;
                border: none;
                border-radius: 19px;
                font-size: 14px;
                font-weight: bold;
                font-family: "Microsoft YaHei", sans-serif;
            }
            QPushButton:hover {
                background-color: #35b8e8;
            }
            QPushButton:pressed {
                background-color: #2da6d4;
            }
            QPushButton:disabled {
                background-color: #555;
                color: #888;
            }
        """)
        self._send_btn.setCursor(Qt.PointingHandCursor)
        self._send_btn.clicked.connect(self._send_message)
        input_layout.addWidget(self._send_btn)

        main_layout.addWidget(input_frame)

        # 初始化心情显示
        self._update_mood_display()

    def _add_welcome_message(self):
        """添加欢迎消息"""
        # 根据心情选择欢迎语
        mood = self._get_current_mood()
        replies = self.MOOD_REPLIES.get(mood, self.MOOD_REPLIES["neutral"])
        greeting = random.choice(replies["greeting"])

        self._add_pet_message(greeting)

    def _get_current_mood(self):
        """获取当前心情状态"""
        if self.emotion_system:
            return self.emotion_system.get_state()
        return "neutral"

    def _update_mood_display(self):
        """更新心情显示标签"""
        mood = self._get_current_mood()
        mood_names = {
            "happy": "开心 😊",
            "sad": "伤心 😢",
            "angry": "生气 😠",
            "tired": "疲惫 😴",
            "hungry": "饥饿 🍖",
            "loving": "亲昵 💕",
            "neutral": "平静 😌",
        }
        mood_text = mood_names.get(mood, "平静 😌")
        self._mood_label.setText(f"心情：{mood_text}")

    def _update_online_time(self):
        """更新在线时长显示"""
        elapsed = int(time.time() - self._start_time)
        hours = elapsed // 3600
        minutes = (elapsed % 3600) // 60
        seconds = elapsed % 60
        self._online_label.setText(f"在线：{hours:02d}:{minutes:02d}:{seconds:02d}")

    def _scroll_to_bottom(self):
        """滚动到底部"""
        QTimer.singleShot(50, lambda: self._scroll_area.verticalScrollBar().setValue(
            self._scroll_area.verticalScrollBar().maximum()
        ))

    def _add_user_message(self, text):
        """添加用户消息"""
        item = MessageItem(text, is_user=True)
        # 插入到 stretch 之前
        count = self._messages_layout.count()
        self._messages_layout.insertWidget(count - 1, item)
        self._scroll_to_bottom()
        return item

    def _add_pet_message(self, text, with_typewriter=True):
        """添加宠物消息（支持打字机效果）"""
        item = MessageItem(text, is_user=False)
        count = self._messages_layout.count()
        self._messages_layout.insertWidget(count - 1, item)

        if with_typewriter:
            self._typing_item = item
            item.start_typewriter(35)
            # 打字完成后滚动
            item.bubble._typewriter_timer.timeout.connect(self._scroll_to_bottom)
        else:
            self._scroll_to_bottom()

        return item

    def _add_system_message(self, text):
        """添加系统消息"""
        item = SystemMessage(text)
        count = self._messages_layout.count()
        self._messages_layout.insertWidget(count - 1, item)
        self._scroll_to_bottom()

    def _send_message(self):
        """发送消息"""
        message = self._input_field.text().strip()
        if not message:
            return

        # 限制消息最大长度
        max_length = 500
        if len(message) > max_length:
            message = message[:max_length] + "..."
            self._add_system_message(f"消息过长，已截断为{max_length}字")

        # 如果正在打字，先完成当前打字
        if self._typing_item and self._typing_item.is_typing():
            self._typing_item.finish_typing()
            self._typing_item = None

        # 显示用户消息
        self._add_user_message(message)
        self._input_field.clear()

        # 发送信号（触发情绪、成长效果）
        self.message_sent.emit(message)

        # 生成回复
        QTimer.singleShot(600, lambda: self._generate_reply(message))

    def _send_quick_reply(self, message):
        """发送快捷回复"""
        self._input_field.setText(message)
        self._send_message()

    def _generate_reply(self, user_message):
        """生成回复 - 优先AI，其次心情状态回复"""
        # 优先使用AI大脑
        if self.ai_brain:
            self.ai_brain.chat_async(user_message, callback=lambda r: self._on_ai_reply(r))
            return

        # 其次尝试AI聊天
        if self.ai_chat and self.ai_chat.is_available():
            self.ai_chat.chat_async(user_message, callback=lambda r: self._on_ai_reply(r))
            return

        # 使用心情状态本地回复
        reply = self._get_mood_reply(user_message)
        self._add_pet_message(reply)

    def _get_mood_reply(self, user_message):
        """根据心情状态和关键词生成回复"""
        mood = self._get_current_mood()
        mood_replies = self.MOOD_REPLIES.get(mood, self.MOOD_REPLIES["neutral"])

        # 匹配关键词意图
        intent = None
        for keyword, keyword_intent in self.KEYWORD_INTENTS.items():
            if keyword in user_message.lower():
                intent = keyword_intent
                break

        # 根据意图选择回复
        if intent and intent in mood_replies:
            return random.choice(mood_replies[intent])

        # 默认回复
        return random.choice(mood_replies["default"])

    def _on_ai_reply(self, reply):
        """AI回复回调 - 确保在主线程执行"""
        QTimer.singleShot(0, lambda: self._add_pet_message(reply))

    def _update_mood(self):
        """更新心情状态"""
        self._update_mood_display()

    def closeEvent(self, event):
        """关闭事件"""
        self._online_timer.stop()
        self.dialog_closed.emit()
        super().closeEvent(event)

    def showEvent(self, event):
        """显示事件 - 刷新心情"""
        super().showEvent(event)
        self._update_mood_display()
        self._input_field.setFocus()


# 测试代码
if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication

    app = QApplication(sys.argv)

    dialog = ChatDialog()
    dialog.show()

    sys.exit(app.exec())
