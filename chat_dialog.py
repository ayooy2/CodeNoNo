"""
对话窗口模块
提供用户与桌宠对话的界面
"""

import json
import random
from pathlib import Path
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLineEdit,
                             QPushButton, QTextEdit, QLabel, QFrame)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QColor


class ChatDialog(QDialog):
    """对话窗口"""

    # 信号
    message_sent = pyqtSignal(str)  # 发送消息信号
    dialog_closed = pyqtSignal()    # 窗口关闭信号
    emotion_feedback = pyqtSignal(str)  # 情绪反馈信号

    # 本地回复关键词
    KEYWORD_REPLIES = {
        "你好": ["你好呀！", "嗨~", "你好！", "喵~你好！"],
        "天气": ["今天天气不错呢~", "记得带伞哦~", "天气真好！"],
        "吃饭": ["该吃饭啦！", "饿了吗？", "想吃什么？"],
        "睡觉": ["晚安~", "好好休息~", "做个好梦！"],
        "加油": ["加油！", "你最棒！", "相信你！", "加油哦！"],
        "累": ["休息一下吧！", "别太累了~", "要不要喝杯水？"],
        "开心": ["太好了！", "开心就好！", "我也很开心！"],
        "难过": ["别难过啦~", "我会陪着你~", "一切都会好起来的！"],
        "谢谢": ["不客气！", "喵~", "这是我应该做的！"],
        "名字": ["我叫超能NoNo！", "我是NoNo~", "你可以叫我NoNo！"],
        "喜欢": ["我也喜欢你！", "喵~最喜欢你了！", "好开心！"],
        "无聊": ["我陪你玩吧！", "要不要一起玩耍？", "我在这里呢~"],
        "代码": ["写代码辛苦了！", "需要帮忙吗？", "加油写代码！"],
        "bug": ["别担心，会找到的！", "休息一下再看！", "debug加油！"],
        "休息": ["好的，休息一下~", "我也要休息了~", "休息好了再继续！"],
    }

    # 默认回复
    DEFAULT_REPLIES = [
        "嗯嗯~", "我在听~", "然后呢？", "这样啊~", "我知道啦~",
        "好的~", "喵~", "嗯！", "继续说~", "我明白了~",
    ]

    def __init__(self, ai_chat=None, ai_brain=None, parent=None):
        super().__init__(parent)

        self.ai_chat = ai_chat
        self.ai_brain = ai_brain
        self.chat_history = []
        self.max_history = 50

        self.setWindowTitle("和NoNo说话")
        self.setFixedSize(400, 500)
        self.setWindowFlags(Qt.Dialog | Qt.WindowStaysOnTopHint | Qt.Tool)

        self.init_ui()

    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(15, 15, 15, 15)

        # 标题
        title_label = QLabel("💬 和NoNo说话")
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

        # 聊天记录显示
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #ecf6ff;
                border: 1px solid rgba(64, 202, 255, 0.3);
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
                font-family: "Microsoft YaHei", sans-serif;
            }
        """)
        layout.addWidget(self.chat_display)

        # 输入区域
        input_layout = QHBoxLayout()

        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("输入你想说的话...")
        self.input_field.setStyleSheet("""
            QLineEdit {
                background-color: #2d2d2d;
                color: #ecf6ff;
                border: 1px solid rgba(64, 202, 255, 0.3);
                border-radius: 15px;
                padding: 10px 15px;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 1px solid #40caff;
            }
        """)
        self.input_field.returnPressed.connect(self.send_message)
        input_layout.addWidget(self.input_field)

        self.send_btn = QPushButton("发送")
        self.send_btn.setStyleSheet("""
            QPushButton {
                background-color: #40caff;
                color: white;
                border: none;
                border-radius: 15px;
                padding: 10px 20px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #35b8e8;
            }
            QPushButton:pressed {
                background-color: #2da6d4;
            }
        """)
        self.send_btn.clicked.connect(self.send_message)
        input_layout.addWidget(self.send_btn)

        layout.addLayout(input_layout)

        # 快捷回复按钮
        quick_layout = QHBoxLayout()

        quick_replies = ["你好！", "在干嘛？", "陪我玩", "加油！"]
        for reply in quick_replies:
            btn = QPushButton(reply)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #333;
                    color: #d4d4d4;
                    border: 1px solid #555;
                    border-radius: 10px;
                    padding: 5px 10px;
                    font-size: 12px;
                }
                QPushButton:hover {
                    background-color: #444;
                    border-color: #40caff;
                }
            """)
            btn.clicked.connect(lambda checked, r=reply: self.send_quick_reply(r))
            quick_layout.addWidget(btn)

        layout.addLayout(quick_layout)

        # 添加欢迎消息
        self.add_message("NoNo", "你好呀！我是超能NoNo，很高兴见到你！", "pet")

    def send_message(self):
        """发送消息"""
        message = self.input_field.text().strip()
        if not message:
            return

        # 显示用户消息
        self.add_message("你", message, "user")

        # 清空输入框
        self.input_field.clear()

        # 发送信号（触发情绪、成长、金币效果）
        self.message_sent.emit(message)

        # 显示互动反馈
        self.add_system_message("心情+5, 亲密+10, 经验+20, 金币+1")

        # 生成回复
        QTimer.singleShot(500, lambda: self.generate_reply(message))

    def send_quick_reply(self, message):
        """发送快捷回复"""
        self.input_field.setText(message)
        self.send_message()

    def generate_reply(self, user_message):
        """生成回复"""
        # 优先使用AI大脑
        if self.ai_brain:
            self.add_message("NoNo", "让我想想...", "thinking")
            self.ai_brain.chat_async(user_message, callback=lambda r: self.show_ai_reply(r))
            return

        # 其次尝试本地关键词回复
        reply = self.get_local_reply(user_message)

        # 如果有AI聊天且本地没有匹配，尝试AI回复
        if reply is None and self.ai_chat and self.ai_chat.is_available():
            self.add_message("NoNo", "让我想想...", "thinking")
            self.ai_chat.chat_async(user_message, callback=lambda r: self.show_ai_reply(r))
            return

        # 使用本地回复
        if reply is None:
            reply = random.choice(self.DEFAULT_REPLIES)

        self.add_message("NoNo", reply, "pet")

    def get_local_reply(self, message):
        """获取本地关键词回复"""
        for keywords, replies in self.KEYWORD_REPLIES.items():
            if keywords in message:
                return random.choice(replies)
        return None

    def show_ai_reply(self, reply):
        """显示AI回复"""
        self.add_message("NoNo", reply, "ai")

    def add_system_message(self, message):
        """添加系统反馈消息（显示互动效果）"""
        html = f'''
        <div style="margin: 3px 0; text-align: center;">
            <span style="color: #666; font-size: 11px; font-style: italic;">{message}</span>
        </div>
        '''
        self.chat_display.append(html)

        # 滚动到底部
        scrollbar = self.chat_display.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def add_message(self, sender, message, msg_type="user"):
        """添加消息到显示区域"""
        # 保存到历史
        self.chat_history.append({
            "sender": sender,
            "message": message,
            "type": msg_type,
        })

        # 限制历史长度
        if len(self.chat_history) > self.max_history:
            self.chat_history = self.chat_history[-self.max_history:]

        # 格式化消息
        if msg_type == "user":
            color = "#40caff"
            align = "right"
        elif msg_type == "pet":
            color = "#FF6B9D"
            align = "left"
        elif msg_type == "ai":
            color = "#4ec9b0"
            align = "left"
        else:
            color = "#dcdcaa"
            align = "left"

        # 添加到显示区域
        html = f'''
        <div style="margin: 5px 0; text-align: {align};">
            <span style="color: {color}; font-weight: bold;">{sender}:</span>
            <span style="color: #ecf6ff;"> {message}</span>
        </div>
        '''
        self.chat_display.append(html)

        # 滚动到底部
        scrollbar = self.chat_display.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def clear_history(self):
        """清空聊天历史"""
        self.chat_history.clear()
        self.chat_display.clear()
        self.add_message("NoNo", "聊天记录已清空~", "pet")

    def closeEvent(self, event):
        """关闭事件"""
        self.dialog_closed.emit()
        super().closeEvent(event)


# 测试代码
if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication

    app = QApplication(sys.argv)

    dialog = ChatDialog()
    dialog.show()

    sys.exit(app.exec())
