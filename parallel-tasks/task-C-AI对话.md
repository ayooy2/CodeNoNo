# Task C: AI 对话模块

## 📋 任务信息

| 项目 | 内容 |
|------|------|
| **任务ID** | Task-C |
| **任务名称** | AI 对话模块开发 |
| **负责文件** | `ai_chat.py`（新建）|
| **预计时间** | 1-2 小时 |
| **前置依赖** | 无 |
| **并行风险** | ✅ 零冲突（独立文件）|

## 🎯 目标

1. 创建独立的 AI 对话模块
2. 支持多种 AI 后端（OpenAI/Claude/本地）
3. 提供简洁的接口供 main.py 调用
4. 处理异步请求和错误

## 📁 可修改的文件

```
✅ ai_chat.py — 新建文件，完全独立
❌ 其他文件 — 不可碰（main.py 的集成由后续任务处理）
```

## 🔧 具体实现步骤

### 步骤1: 创建 ai_chat.py 基础框架

```python
"""
AI 对话模块
支持 OpenAI/Claude API，提供简洁接口
"""

import json
import threading
from pathlib import Path
from typing import Optional, Callable

# 尝试导入AI库
try:
    import openai
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False

try:
    import anthropic
    HAS_ANTHROPIC = True
except ImportError:
    HAS_ANTHROPIC = False


class AIChat:
    """AI 对话管理器"""
    
    def __init__(self, config_path: str = None):
        """
        初始化 AI 对话模块
        
        Args:
            config_path: 配置文件路径（可选）
        """
        self.config = self._load_config(config_path)
        self.conversation_history = []
        self.max_history = 10  # 保留最近10轮对话
        
        # 回调函数
        self.on_response: Optional[Callable[[str], None]] = None
        self.on_error: Optional[Callable[[str], None]] = None
        
        # 初始化AI客户端
        self._init_client()
    
    def _load_config(self, config_path: str) -> dict:
        """加载配置"""
        default_config = {
            "provider": "openai",  # openai / anthropic / local
            "api_key": "",
            "model": "gpt-3.5-turbo",
            "max_tokens": 150,
            "temperature": 0.7,
            "system_prompt": "你是一个可爱的桌面宠物NoNo，说话简短可爱，用中文回复。"
        }
        
        if config_path and Path(config_path).exists():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                    default_config.update(user_config)
            except Exception as e:
                print(f"[AIChat] 配置加载失败: {e}")
        
        return default_config
    
    def _init_client(self):
        """初始化AI客户端"""
        self.client = None
        provider = self.config.get("provider", "openai")
        
        if provider == "openai" and HAS_OPENAI:
            api_key = self.config.get("api_key", "")
            if api_key:
                self.client = openai.OpenAI(api_key=api_key)
                print("[AIChat] OpenAI 客户端已初始化")
        
        elif provider == "anthropic" and HAS_ANTHROPIC:
            api_key = self.config.get("api_key", "")
            if api_key:
                self.client = anthropic.Anthropic(api_key=api_key)
                print("[AIChat] Claude 客户端已初始化")
        
        else:
            print(f"[AIChat] AI提供商 '{provider}' 不可用")
    
    def is_available(self) -> bool:
        """检查AI是否可用"""
        return self.client is not None
    
    def chat(self, message: str, callback: Callable[[str], None] = None) -> str:
        """
        发送消息并获取回复（同步版本）
        
        Args:
            message: 用户消息
            callback: 可选的回调函数（用于异步）
            
        Returns:
            AI回复文本
        """
        if not self.is_available():
            error_msg = "AI服务不可用，请检查配置"
            if callback:
                callback(error_msg)
            return error_msg
        
        # 添加到历史
        self.conversation_history.append({"role": "user", "content": message})
        
        # 裁剪历史
        if len(self.conversation_history) > self.max_history * 2:
            self.conversation_history = self.conversation_history[-self.max_history * 2:]
        
        try:
            response = self._call_api()
            self.conversation_history.append({"role": "assistant", "content": response})
            
            if callback:
                callback(response)
            return response
            
        except Exception as e:
            error_msg = f"AI请求失败: {str(e)}"
            if self.on_error:
                self.on_error(error_msg)
            if callback:
                callback(error_msg)
            return error_msg
    
    def chat_async(self, message: str, callback: Callable[[str], None] = None):
        """
        异步发送消息（在新线程中执行）
        
        Args:
            message: 用户消息
            callback: 完成后的回调函数
        """
        thread = threading.Thread(
            target=self.chat,
            args=(message, callback),
            daemon=True
        )
        thread.start()
    
    def _call_api(self) -> str:
        """调用AI API"""
        provider = self.config.get("provider", "openai")
        
        if provider == "openai":
            return self._call_openai()
        elif provider == "anthropic":
            return self._call_anthropic()
        else:
            raise ValueError(f"不支持的AI提供商: {provider}")
    
    def _call_openai(self) -> str:
        """调用 OpenAI API"""
        messages = [
            {"role": "system", "content": self.config["system_prompt"]}
        ] + self.conversation_history
        
        response = self.client.chat.completions.create(
            model=self.config.get("model", "gpt-3.5-turbo"),
            messages=messages,
            max_tokens=self.config.get("max_tokens", 150),
            temperature=self.config.get("temperature", 0.7)
        )
        
        return response.choices[0].message.content
    
    def _call_anthropic(self) -> str:
        """调用 Claude API"""
        # Claude 的消息格式
        messages = []
        for msg in self.conversation_history:
            messages.append({"role": msg["role"], "content": msg["content"]})
        
        response = self.client.messages.create(
            model=self.config.get("model", "claude-3-haiku-20240307"),
            max_tokens=self.config.get("max_tokens", 150),
            system=self.config["system_prompt"],
            messages=messages
        )
        
        return response.content[0].text
    
    def set_context(self, context: dict):
        """
        设置对话上下文（宠物状态等）
        
        Args:
            context: 包含宠物状态的字典
        """
        # 构建上下文提示
        state = context.get("state", "idle")
        happiness = context.get("happiness", 80)
        
        context_prompt = f"当前状态: {state}, 心情值: {happiness}"
        
        # 更新系统提示
        self.config["system_prompt"] = (
            f"{self.config['system_prompt']}\n"
            f"当前状态: {context_prompt}"
        )
    
    def clear_history(self):
        """清空对话历史"""
        self.conversation_history.clear()
    
    def get_history(self) -> list:
        """获取对话历史"""
        return self.conversation_history.copy()
    
    def update_config(self, new_config: dict):
        """更新配置"""
        self.config.update(new_config)
        self._init_client()


# ==================== 使用示例 ====================

if __name__ == "__main__":
    # 测试代码
    ai = AIChat()
    
    if ai.is_available():
        print("AI服务可用")
        response = ai.chat("你好")
        print(f"AI回复: {response}")
    else:
        print("AI服务不可用，请配置API密钥")
        print("配置方法：")
        print("1. 设置环境变量 OPENAI_API_KEY")
        print("2. 或创建 config/ai_config.json")
```

### 步骤2: 创建 AI 配置文件

创建 `config/ai_config.json`（可选）：

```json
{
    "provider": "openai",
    "api_key": "your-api-key-here",
    "model": "gpt-3.5-turbo",
    "max_tokens": 150,
    "temperature": 0.7,
    "system_prompt": "你是一个可爱的桌面宠物NoNo，说话简短可爱，用中文回复。回复控制在50字以内。"
}
```

### 步骤3: 添加本地回退方案

如果没有API密钥，提供本地简单回复：

```python
# 在 AIChat 类中添加

def _local_reply(self, message: str) -> str:
    """本地简单回复（当AI不可用时）"""
    # 简单的关键词匹配
    keywords = {
        "你好": ["你好呀！", "嗨~", "你好！"],
        "天气": ["今天天气不错呢~", "记得带伞哦~"],
        "吃饭": ["该吃饭啦！", "饿了吗？"],
        "睡觉": ["晚安~", "好好休息~"],
        "加油": ["加油！", "你最棒！", "相信你！"],
    }
    
    import random
    for key, replies in keywords.items():
        if key in message:
            return random.choice(replies)
    
    # 默认回复
    defaults = [
        "嗯嗯~", "我在听~", "然后呢？", 
        "这样啊~", "我知道啦~", "好的~"
    ]
    return random.choice(defaults)
```

## 🧪 测试检查清单

- [ ] ai_chat.py 文件创建成功
- [ ] 类定义正确，接口完整
- [ ] 有清晰的使用示例
- [ ] 错误处理完善
- [ ] 支持异步调用
- [ ] 本地回退方案可用
- [ ] 配置文件格式正确
- [ ] 没有语法错误

## ⚠️ 注意事项

1. **完全独立** — 不要修改任何现有文件
2. **接口清晰** — 其他任务需要知道如何调用
3. **错误处理** — 所有异常都要捕获并友好提示
4. **异步支持** — AI请求可能很慢，必须支持异步
5. **本地回退** — 没有API时也要能用

## 📝 提交规范

```
[Task-C] 简短描述

示例：
[Task-C] 创建 AIChat 基础框架
[Task-C] 实现 OpenAI API 调用
[Task-C] 添加本地回退方案
```

---

*任务版本: v1.0*
*创建时间: 2026-06-17*
*终端: 终端C（AI对话开发专用）*
