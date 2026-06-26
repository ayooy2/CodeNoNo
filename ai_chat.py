"""
AI 对话模块
支持 OpenAI API，提供简洁接口
"""

import json
import threading
from pathlib import Path
from typing import Optional, Callable

try:
    import openai
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False


class AIChat:
    """AI 对话管理器"""

    def __init__(self, config_path=None):
        self.config = self._load_config(config_path)
        self.history = []
        self.max_history = 10
        self.on_response = None
        self.on_error = None
        self._init_client()

    def _load_config(self, config_path):
        default = {
            "provider": "openai",
            "api_key": "",
            "model": "gpt-3.5-turbo",
            "max_tokens": 150,
            "temperature": 0.7,
            "system_prompt": "你是一个可爱的桌面宠物NoNo，说话简短可爱，用中文回复。回复控制在50字以内。"
        }
        if config_path:
            p = Path(config_path)
            if p.exists():
                try:
                    with open(p, 'r', encoding='utf-8') as f:
                        default.update(json.load(f))
                except Exception as e:
                    print(f"[AIChat] 加载配置失败: {e}")
        return default

    def _init_client(self):
        self.client = None
        if HAS_OPENAI and self.config.get("api_key"):
            try:
                self.client = openai.OpenAI(api_key=self.config["api_key"])
            except Exception as e:
                print(f"[AIChat] AI客户端初始化失败: {e}")

    def is_available(self):
        return self.client is not None

    def chat(self, message, callback=None):
        """同步对话"""
        if not self.is_available():
            reply = self._local_reply(message)
            if callback:
                callback(reply)
            return reply

        self.history.append({"role": "user", "content": message})
        if len(self.history) > self.max_history * 2:
            self.history = self.history[-self.max_history * 2:]

        try:
            messages = [{"role": "system", "content": self.config["system_prompt"]}] + self.history
            response = self.client.chat.completions.create(
                model=self.config.get("model", "gpt-3.5-turbo"),
                messages=messages,
                max_tokens=self.config.get("max_tokens", 150),
                temperature=self.config.get("temperature", 0.7),
                timeout=30
            )
            reply = response.choices[0].message.content
            self.history.append({"role": "assistant", "content": reply})
            if callback:
                callback(reply)
            return reply
        except Exception as e:
            error_msg = f"AI请求失败: {e}"
            print(f"[AIChat] {error_msg}")
            if self.on_error:
                self.on_error(error_msg)
            reply = self._local_reply(message)
            # 将fallback回复也加入历史，保持对话一致性
            self.history.append({"role": "assistant", "content": reply})
            if callback:
                callback(reply)
            return reply

    def chat_async(self, message, callback=None):
        """异步对话"""
        def _run():
            try:
                self.chat(message, callback)
            except Exception as e:
                print(f"[AIChat] 异步对话线程异常: {e}")
                if self.on_error:
                    self.on_error(f"对话异常: {e}")
                if callback:
                    callback("抱歉，出了点问题~")
        threading.Thread(target=_run, daemon=True).start()

    def _local_reply(self, message):
        """本地回复（AI不可用时）"""
        import random
        keywords = {
            "你好": ["你好呀！", "嗨~", "你好！"],
            "天气": ["今天天气不错呢~", "记得带伞哦~"],
            "吃饭": ["该吃饭啦！", "饿了吗？"],
            "睡觉": ["晚安~", "好好休息~"],
            "加油": ["加油！", "你最棒！", "相信你！"],
        }
        for key, replies in keywords.items():
            if key in message:
                return random.choice(replies)
        defaults = ["嗯嗯~", "我在听~", "然后呢？", "这样啊~", "我知道啦~", "好的~"]
        return random.choice(defaults)

    def set_context(self, context):
        """设置上下文"""
        state = context.get("state", "idle")
        self.config["system_prompt"] = f"{self.config['system_prompt']}\n当前状态: {state}"

    def clear_history(self):
        self.history.clear()
