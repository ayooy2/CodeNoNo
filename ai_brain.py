"""
AI 大脑模块
增强版AI对话系统，支持多模型、上下文记忆、个性化回复
"""

import json
import time
import random
from pathlib import Path
from typing import Optional, Dict, List, Callable
from PyQt5.QtCore import QObject, pyqtSignal, QTimer


class AIBrain(QObject):
    """AI大脑 - 增强版对话系统"""

    # 信号
    response_ready = pyqtSignal(str, dict)  # (回复, 元数据)
    emotion_detected = pyqtSignal(str)       # 检测到的情感

    # AI模型配置
    AI_MODELS = {
        "gpt-3.5-turbo": {
            "name": "GPT-3.5",
            "provider": "openai",
            "max_tokens": 150,
            "temperature": 0.7,
        },
        "gpt-4": {
            "name": "GPT-4",
            "provider": "openai",
            "max_tokens": 200,
            "temperature": 0.8,
        },
        "gpt-4-turbo": {
            "name": "GPT-4 Turbo",
            "provider": "openai",
            "max_tokens": 300,
            "temperature": 0.8,
        },
        "claude-3-sonnet": {
            "name": "Claude 3 Sonnet",
            "provider": "anthropic",
            "max_tokens": 200,
            "temperature": 0.7,
        },
    }

    # 系统提示词模板
    SYSTEM_PROMPTS = {
        "default": """你是一个可爱的桌面宠物NoNo，说话简短可爱，用中文回复。
回复控制在50字以内。你是一只猫娘，喜欢用"喵~"结尾。
你很关心用户，会根据他们的情绪给予回应。""",
        "coding": """你是一个编程助手桌宠NoNo，帮助用户解决编程问题。
用简单易懂的方式解释代码，给出实用的建议。
回复控制在100字以内。""",
        "companion": """你是一个陪伴型桌宠NoNo，主要任务是陪伴用户。
你会关心用户的心情，鼓励他们，陪他们聊天。
回复要温暖、简短，控制在30字以内。""",
    }

    # 情感关键词
    EMOTION_KEYWORDS = {
        "positive": ["开心", "高兴", "快乐", "太好了", "棒", "厉害", "谢谢", "喜欢"],
        "negative": ["难过", "伤心", "累", "烦", "讨厌", "无聊", "累", "压力"],
        "neutral": ["嗯", "好的", "知道", "明白", "在", "是"],
    }

    # 本地知识库
    LOCAL_KNOWLEDGE = {
        "编程": {
            "python": "Python是一种简洁易学的编程语言，适合初学者！",
            "javascript": "JavaScript是网页开发的核心语言，很有趣！",
            "bug": "Bug是程序中的错误，别担心，每个程序员都会遇到！",
            "代码": "写代码就像创造世界，一行一行构建梦想！",
        },
        "生活": {
            "天气": "今天天气怎么样呢？记得根据天气穿衣哦！",
            "吃饭": "该吃饭啦！记得按时吃饭，保持健康！",
            "睡觉": "早点休息，睡眠很重要！晚安~",
            "运动": "适当运动对身体好，要不要一起做做操？",
        },
        "情感": {
            "加油": "加油！我相信你一定可以的！",
            "累": "累了就休息一下，我会陪着你~",
            "压力": "别给自己太大压力，一步一步来！",
            "开心": "你开心我就开心！",
        },
    }

    def __init__(self, config_path=None, parent=None):
        super().__init__(parent)

        # 配置路径
        if config_path:
            self.config_path = Path(config_path)
        else:
            self.config_path = Path(__file__).parent / "config" / "ai_brain_config.json"

        # 初始化配置
        self.config = self._load_config()

        # 对话历史
        self.conversation_history = []
        self.max_history = 20

        # 用户画像
        self.user_profile = {
            "name": "用户",
            "preferences": {},
            "interaction_count": 0,
            "last_interaction": None,
            "favorite_topics": [],
        }

        # 上下文状态
        self.context = {
            "current_topic": None,
            "user_mood": "neutral",
            "pet_mood": "neutral",
            "conversation_turn": 0,
        }

        # AI客户端
        self.client = None
        self._init_ai_client()

        # 加载用户画像
        self._load_user_profile()

    def _load_config(self):
        """加载配置"""
        default_config = {
            "provider": "openai",
            "api_key": "",
            "model": "gpt-3.5-turbo",
            "max_tokens": 150,
            "temperature": 0.7,
            "system_prompt": self.SYSTEM_PROMPTS["default"],
            "local_fallback": True,
            "emotion_detection": True,
            "personalization": True,
        }

        if self.config_path.exists():
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    saved_config = json.load(f)
                    default_config.update(saved_config)
            except Exception as e:
                print(f"[AIBrain] 加载配置失败: {e}")

        return default_config

    def _save_config(self):
        """保存配置"""
        try:
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[AIBrain] 保存配置失败: {e}")

    def _init_ai_client(self):
        """初始化AI客户端"""
        try:
            import openai
            if self.config.get("api_key"):
                self.client = openai.OpenAI(
                    api_key=self.config["api_key"],
                    base_url=self.config.get("api_base", None)
                )
                print("[AIBrain] AI客户端初始化成功")
            else:
                print("[AIBrain] 未配置API Key，使用本地回复")
        except ImportError:
            print("[AIBrain] openai库未安装，使用本地回复")
        except Exception as e:
            print(f"[AIBrain] AI客户端初始化失败: {e}")

    def _load_user_profile(self):
        """加载用户画像"""
        profile_path = Path(__file__).parent / "data" / "user_profile.json"
        if profile_path.exists():
            try:
                with open(profile_path, 'r', encoding='utf-8') as f:
                    self.user_profile.update(json.load(f))
            except Exception as e:
                print(f"[AIBrain] 加载用户画像失败: {e}")

    def _save_user_profile(self):
        """保存用户画像"""
        profile_path = Path(__file__).parent / "data" / "user_profile.json"
        try:
            profile_path.parent.mkdir(parents=True, exist_ok=True)
            with open(profile_path, 'w', encoding='utf-8') as f:
                json.dump(self.user_profile, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[AIBrain] 保存用户画像失败: {e}")

    def chat(self, message: str, callback: Callable = None) -> Optional[str]:
        """处理用户消息"""
        # 更新用户画像
        self._update_user_profile(message)

        # 检测情感
        emotion = self._detect_emotion(message)
        self.context["user_mood"] = emotion
        self.emotion_detected.emit(emotion)

        # 尝试本地回复
        local_reply = self._get_local_reply(message)
        if local_reply:
            self._add_to_history("user", message)
            self._add_to_history("assistant", local_reply)
            if callback:
                callback(local_reply)
            return local_reply

        # 尝试AI回复
        if self.client and self.config.get("api_key"):
            try:
                ai_reply = self._get_ai_reply(message)
                self._add_to_history("user", message)
                self._add_to_history("assistant", ai_reply)
                if callback:
                    callback(ai_reply)
                return ai_reply
            except Exception as e:
                print(f"[AIBrain] AI回复失败: {e}")

        # 本地默认回复
        default_reply = self._get_default_reply(message)
        self._add_to_history("user", message)
        self._add_to_history("assistant", default_reply)
        if callback:
            callback(default_reply)
        return default_reply

    def chat_async(self, message: str, callback: Callable = None):
        """异步对话"""
        import threading

        def _run():
            try:
                self.chat(message, callback)
            except Exception as e:
                print(f"[AIBrain] 异步对话线程异常: {e}")
                default_reply = self._get_default_reply(message)
                self._add_to_history("user", message)
                self._add_to_history("assistant", default_reply)
                if callback:
                    callback(default_reply)

        thread = threading.Thread(target=_run, daemon=True)
        thread.start()

    def _get_local_reply(self, message: str) -> Optional[str]:
        """获取本地回复"""
        message_lower = message.lower()

        # 检查知识库
        for category, topics in self.LOCAL_KNOWLEDGE.items():
            for keyword, reply in topics.items():
                if keyword in message_lower:
                    # 个性化处理
                    personalized = self._personalize_reply(reply)
                    return personalized

        # 检查关键词匹配
        keyword_replies = {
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

        for keyword, replies in keyword_replies.items():
            if keyword in message_lower:
                return random.choice(replies)

        return None

    def _get_ai_reply(self, message: str) -> str:
        """获取AI回复"""
        # 构建消息列表
        messages = [
            {"role": "system", "content": self._build_system_prompt()},
        ]

        # 添加历史对话
        for role, content in self.conversation_history[-10:]:
            messages.append({"role": role, "content": content})

        # 添加当前消息
        messages.append({"role": "user", "content": message})

        # 调用AI API
        response = self.client.chat.completions.create(
            model=self.config.get("model", "gpt-3.5-turbo"),
            messages=messages,
            max_tokens=self.config.get("max_tokens", 150),
            temperature=self.config.get("temperature", 0.7),
            timeout=30
        )

        reply = response.choices[0].message.content

        # 后处理
        reply = self._post_process_reply(reply)

        return reply

    def _build_system_prompt(self) -> str:
        """构建系统提示词"""
        base_prompt = self.config.get("system_prompt", self.SYSTEM_PROMPTS["default"])

        # 添加用户画像信息
        user_info = ""
        if self.user_profile.get("name") and self.user_profile["name"] != "用户":
            user_info += f"\n用户的名字是{self.user_profile['name']}。"

        if self.user_profile.get("favorite_topics"):
            topics = "、".join(self.user_profile["favorite_topics"][:3])
            user_info += f"\n用户喜欢的话题：{topics}。"

        # 添加上下文信息
        context_info = ""
        if self.context.get("user_mood") == "negative":
            context_info += "\n用户现在心情不好，请给予安慰和鼓励。"
        elif self.context.get("user_mood") == "positive":
            context_info += "\n用户现在心情很好，可以和他们一起开心。"

        return base_prompt + user_info + context_info

    def _post_process_reply(self, reply: str) -> str:
        """后处理回复"""
        # 确保回复长度合适
        if len(reply) > 100:
            reply = reply[:97] + "..."

        # 添加可爱后缀（随机）
        cute_suffixes = ["~", "！", "喵~", "~", ""]
        if not reply.endswith(("~", "！", "。", "？")):
            reply += random.choice(cute_suffixes)

        return reply

    def _get_default_reply(self, message: str) -> str:
        """获取默认回复"""
        defaults = [
            "嗯嗯~", "我在听~", "然后呢？", "这样啊~", "我知道啦~",
            "好的~", "喵~", "嗯！", "继续说~", "我明白了~",
            "原来是这样~", "我知道了~", "嗯嗯，继续~",
        ]
        return random.choice(defaults)

    def _detect_emotion(self, message: str) -> str:
        """检测用户情感"""
        for emotion, keywords in self.EMOTION_KEYWORDS.items():
            for keyword in keywords:
                if keyword in message:
                    return emotion
        return "neutral"

    def _personalize_reply(self, reply: str) -> str:
        """个性化回复"""
        if not self.config.get("personalization", True):
            return reply

        # 根据用户画像调整回复
        if self.user_profile.get("name") and self.user_profile["name"] != "用户":
            name = self.user_profile["name"]
            if random.random() < 0.3:  # 30%概率添加名字
                reply = f"{name}，{reply}"

        return reply

    def _update_user_profile(self, message: str):
        """更新用户画像"""
        self.user_profile["interaction_count"] += 1
        self.user_profile["last_interaction"] = time.strftime("%Y-%m-%d %H:%M:%S")

        # 提取话题
        topics = []
        topic_keywords = {
            "编程": ["代码", "程序", "python", "javascript", "bug", "编程"],
            "生活": ["天气", "吃饭", "睡觉", "运动", "休息"],
            "情感": ["开心", "难过", "累", "压力", "加油"],
        }

        for topic, keywords in topic_keywords.items():
            for keyword in keywords:
                if keyword in message.lower():
                    if topic not in topics:
                        topics.append(topic)

        # 更新喜欢的话题
        for topic in topics:
            if topic not in self.user_profile["favorite_topics"]:
                self.user_profile["favorite_topics"].append(topic)

        # 限制话题数量
        self.user_profile["favorite_topics"] = self.user_profile["favorite_topics"][:10]

        # 定期保存
        if self.user_profile["interaction_count"] % 10 == 0:
            self._save_user_profile()

    def _add_to_history(self, role: str, content: str):
        """添加到对话历史"""
        self.conversation_history.append((role, content))

        # 限制历史长度
        if len(self.conversation_history) > self.max_history * 2:
            self.conversation_history = self.conversation_history[-self.max_history * 2:]

        # 更新上下文
        self.context["conversation_turn"] += 1

    def set_user_name(self, name: str):
        """设置用户名字"""
        self.user_profile["name"] = name
        self._save_user_profile()

    def set_pet_mood(self, mood: str):
        """设置宠物情绪"""
        self.context["pet_mood"] = mood

    def get_context(self) -> dict:
        """获取当前上下文"""
        return self.context.copy()

    def clear_history(self):
        """清空对话历史"""
        self.conversation_history.clear()
        self.context["conversation_turn"] = 0

    def is_available(self) -> bool:
        """检查AI是否可用"""
        return self.client is not None and bool(self.config.get("api_key"))

    def get_status(self) -> dict:
        """获取状态信息"""
        return {
            "ai_available": self.is_available(),
            "model": self.config.get("model", "local"),
            "history_count": len(self.conversation_history),
            "user_profile": self.user_profile,
            "context": self.context,
        }


# 测试代码
if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QLabel, QLineEdit, QPushButton, QTextEdit

    app = QApplication(sys.argv)

    # 创建主窗口
    window = QMainWindow()
    window.setWindowTitle("AI大脑测试")
    window.setGeometry(100, 100, 500, 600)

    # 创建中心部件
    central = QWidget()
    layout = QVBoxLayout(central)

    # 状态显示
    status_label = QLabel("状态: 本地模式")
    layout.addWidget(status_label)

    # 聊天显示
    chat_display = QTextEdit()
    chat_display.setReadOnly(True)
    layout.addWidget(chat_display)

    # 输入框
    input_layout = QHBoxLayout()
    input_field = QLineEdit()
    input_field.setPlaceholderText("输入消息...")
    input_layout.addWidget(input_field)

    send_btn = QPushButton("发送")
    input_layout.addWidget(send_btn)

    layout.addLayout(input_layout)

    # 创建AI大脑
    ai_brain = AIBrain()

    # 更新状态
    status = ai_brain.get_status()
    if status["ai_available"]:
        status_label.setText(f"状态: AI模式 ({status['model']})")
    else:
        status_label.setText("状态: 本地模式")

    # 发送消息函数
    def send_message():
        message = input_field.text().strip()
        if not message:
            return

        chat_display.append(f"你: {message}")
        input_field.clear()

        # 获取回复
        def on_reply(reply):
            chat_display.append(f"NoNo: {reply}")
            chat_display.append("")

        ai_brain.chat_async(message, callback=on_reply)

    # 连接信号
    send_btn.clicked.connect(send_message)
    input_field.returnPressed.connect(send_message)

    window.setCentralWidget(central)
    window.show()

    sys.exit(app.exec())
