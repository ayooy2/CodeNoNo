# CodeNoNo v3.0 升级任务清单

## 项目概况

- **位置：** E:\Aup\desktop pet
- **当前版本：** v2.0，main.py 约 470 行
- **技术栈：** Python 3.10 + PyQt5 + OpenCV + YOLOv8
- **目标：** 完成音效集成、皮肤集成、设置集成、质感升级、AI对话

## 现有文件

| 文件 | 状态 | 说明 |
|------|------|------|
| main.py | 主程序 | 已有核心功能，需要修改 |
| gesture.py | 手势识别 | 不要修改 |
| sound_manager.py | 音效管理 | 已写好，需要集成到 main.py |
| skin_manager.py | 皮肤管理 | 已写好，需要集成到 main.py |
| settings_dialog.py | 设置对话框 | 已写好，需要集成到 main.py |
| launcher.py | 调试启动器 | 不要修改 |
| generate_sprites.py | 动画生成 | 不要修改 |
| config.json | 配置文件 | 需要更新 |

---

## 任务一：集成音效系统

### 目标
将 SoundManager 集成到 main.py，在交互时播放音效。

### 修改文件
- main.py

### 具体步骤

**1.1 添加导入**
在 main.py 顶部 `from gesture import GestureDetector` 之后添加：
```python
from sound_manager import SoundManager
```

**1.2 初始化**
在 `CodeNoNo.__init__()` 中 `self.bubble = ChatBubble()` 之后添加：
```python
# 音效管理
self.sound = SoundManager(self.base_path / "assets")
```

**1.3 添加音效播放封装方法**
在 CodeNoNo 类中添加新方法：
```python
def play_sound(self, name):
    """播放音效（安全调用）"""
    if hasattr(self, 'sound') and self.sound:
        self.sound.play(name)
```

**1.4 在交互点调用音效**

在 `on_click()` 方法中，`self.set_state("jumping")` 之后添加：
```python
self.play_sound("click")
```

在 `on_gesture_called()` 方法中，`self._gesture_calling = True` 之后添加：
```python
self.play_sound("greeting")
```

在 `mouseReleaseEvent()` 方法中，拖拽结束 `self.set_state("idle")` 之后添加：
```python
self.play_sound("drop")
```

### 测试
运行 `python main.py`，点击桌宠应有音效（如果 assets/sounds/ 下有 wav 文件）。

---

## 任务二：集成皮肤系统

### 目标
将 SkinManager 集成到 main.py，支持皮肤切换。

### 修改文件
- main.py

### 具体步骤

**2.1 添加导入**
在 main.py 顶部添加：
```python
from skin_manager import SkinManager
```

**2.2 初始化**
在 `CodeNoNo.__init__()` 中音效初始化之后添加：
```python
# 皮肤管理
self.skin_mgr = SkinManager(self.base_path / "assets")
```

**2.3 修改 load_movies 方法**
将现有的 `load_movies()` 方法替换为支持皮肤的版本：
```python
def load_movies(self):
    """加载动画，优先使用当前皮肤"""
    self.movies = {}
    
    # 尝试从当前皮肤加载
    if hasattr(self, 'skin_mgr') and self.skin_mgr:
        skin = self.skin_mgr.get_current_skin()
        if skin:
            skin.load_animations()
            for anim_type, gif_path in skin.animations.items():
                if anim_type in [s for s in STATES]:
                    movie = QMovie(gif_path)
                    movie.setScaledSize(QSize(self.pet_w, self.pet_h))
                    movie.frameChanged.connect(lambda f, s=anim_type: self.on_frame_changed(s, f))
                    self.movies[anim_type] = movie
    
    # 回退到默认动画
    for state_name, info in STATES.items():
        if state_name not in self.movies:
            gif_file = self.gif_path / info["gif"]
            if gif_file.exists():
                movie = QMovie(str(gif_file))
                movie.setScaledSize(QSize(self.pet_w, self.pet_h))
                movie.frameChanged.connect(lambda f, s=state_name: self.on_frame_changed(s, f))
                self.movies[state_name] = movie
```

**2.4 添加皮肤切换方法**
```python
def change_skin(self, skin_id):
    """切换皮肤"""
    if hasattr(self, 'skin_mgr') and self.skin_mgr:
        if self.skin_mgr.set_current_skin(skin_id):
            self.load_movies()
            self.set_state(self.current_state)
            return True
    return False
```

### 测试
运行 `python main.py`，程序应正常启动（皮肤功能在设置界面中使用）。

---

## 任务三：集成设置界面

### 目标
将 SettingsDialog 集成到 main.py，在右键菜单中添加设置选项。

### 修改文件
- main.py

### 具体步骤

**3.1 添加导入**
在 main.py 顶部添加：
```python
from settings_dialog import SettingsDialog
import json
```

**3.2 初始化**
在 `CodeNoNo.__init__()` 中皮肤初始化之后添加：
```python
# 配置
self.config = self._load_config()

# 设置对话框（延迟创建）
self.settings_dlg = None
```

**3.3 添加配置管理方法**
```python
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
                default.update(json.load(f))
        except Exception:
            pass
    return default

def _save_config(self):
    """保存配置文件"""
    try:
        with open(self.base_path / "config.json", 'w', encoding='utf-8') as f:
            json.dump(self.config, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"[Config] 保存失败: {e}")
```

**3.4 添加设置对话框方法**
```python
def open_settings(self):
    """打开设置对话框"""
    if self.settings_dlg is None:
        self.settings_dlg = SettingsDialog(
            config=self.config,
            skin_manager=getattr(self, 'skin_mgr', None),
            sound_manager=getattr(self, 'sound', None),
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
```

**3.5 修改右键菜单**
在 `show_menu()` 方法中，在 `menu.addSeparator()` 和 `quit_action` 之间添加：
```python
# 设置选项
settings_action = QAction("⚙️ 设置", self)
settings_action.triggered.connect(self.open_settings)
menu.addAction(settings_action)
```

### 测试
运行 `python main.py`，右键菜单应有"设置"选项，点击可打开设置对话框。

---

## 任务四：质感升级

### 目标
提升视觉效果：窗口阴影、鼠标悬停、气泡美化。

### 修改文件
- main.py

### 具体步骤

**4.1 添加导入**
在 main.py 顶部添加：
```python
from PyQt5.QtWidgets import QGraphicsDropShadowEffect
```

**4.2 添加窗口阴影**
在 `CodeNoNo.__init__()` 中 `self.init_ui()` 之后添加：
```python
# 窗口阴影
shadow = QGraphicsDropShadowEffect(self)
shadow.setBlurRadius(12)
shadow.setColor(QColor(0, 0, 0, 60))
shadow.setOffset(2, 2)
self.setGraphicsEffect(shadow)
```

**4.3 添加鼠标悬停效果**
在 CodeNoNo 类中添加：
```python
def enterEvent(self, event):
    """鼠标进入"""
    self.setCursor(Qt.PointingHandCursor)

def leaveEvent(self, event):
    """鼠标离开"""
    self.setCursor(Qt.ArrowCursor)
```

**4.4 优化气泡样式**
修改 `ChatBubble.paintEvent()` 方法，将气泡背景改为渐变：
```python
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
```

### 测试
运行 `python main.py`，窗口应有阴影效果，鼠标悬停时变手型，气泡应有渐变效果。

---

## 任务五：创建 AI 对话模块

### 目标
创建独立的 AI 对话模块 ai_chat.py。

### 修改文件
- 新建 ai_chat.py

### 具体步骤

创建 `ai_chat.py` 文件，内容如下：

```python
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
                except Exception:
                    pass
        return default

    def _init_client(self):
        self.client = None
        if HAS_OPENAI and self.config.get("api_key"):
            try:
                self.client = openai.OpenAI(api_key=self.config["api_key"])
            except Exception:
                pass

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
                temperature=self.config.get("temperature", 0.7)
            )
            reply = response.choices[0].message.content
            self.history.append({"role": "assistant", "content": reply})
            if callback:
                callback(reply)
            return reply
        except Exception as e:
            error_msg = f"AI请求失败: {e}"
            if self.on_error:
                self.on_error(error_msg)
            reply = self._local_reply(message)
            if callback:
                callback(reply)
            return reply

    def chat_async(self, message, callback=None):
        """异步对话"""
        threading.Thread(target=self.chat, args=(message, callback), daemon=True).start()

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
```

### 测试
```python
python -c "from ai_chat import AIChat; ai = AIChat(); print(ai.chat('你好'))"
```
应输出本地回复（因为没有API密钥）。

---

## 任务六：更新配置文件

### 目标
更新 config.json，添加新配置项。

### 修改文件
- config.json

### 具体步骤

确保 config.json 包含以下字段：
```json
{
    "pet_name": "超能NoNo",
    "window_size": 200,
    "auto_start": false,
    "minimize_to_tray": false,
    "drag_enabled": true,
    "auto_move": true,
    "opacity": 100,
    "sound_enabled": true,
    "sound_volume": 0.5,
    "current_skin": "default",
    "animations": { ... },
    "stats": { ... },
    "timers": { ... }
}
```

---

## 任务七：更新项目看板

### 目标
更新 project.html，反映 v3.0 的变化。

### 修改文件
- project.html

### 具体步骤

**7.1 更新统计数据**
- 动画状态：9（不变）
- 已实现功能：13 → 16
- 代码行数：~420 → ~800
- 核心文件：1 → 5

**7.2 更新进度**
- 65% → 80%

**7.3 更新功能清单**
添加新行：
- 音效系统 → SoundManager 集成 → ✓ 完成
- 皮肤切换 → SkinManager 集成 → ✓ 完成
- 设置界面 → SettingsDialog 集成 → ✓ 完成
- AI 对话 → AIChat 模块 → ✓ 完成

**7.4 添加更新日志**
在日志最前面添加：
```
06-17 | 新增 | v3.0 功能集成
集成音效系统、皮肤系统、设置界面。新增 AI 对话模块。质感升级（阴影、悬停、气泡美化）。
```

---

## 执行顺序

建议按以下顺序执行，每完成一步测试一次：

1. 任务一（音效集成）→ 测试
2. 任务二（皮肤集成）→ 测试
3. 任务三（设置集成）→ 测试
4. 任务四（质感升级）→ 测试
5. 任务五（AI对话模块）→ 测试
6. 任务六（配置更新）→ 测试
7. 任务七（看板更新）

---

## 注意事项

1. 每次修改 main.py 后运行 `python main.py` 测试
2. 如果程序崩溃，检查导入和初始化是否正确
3. 音效需要 assets/sounds/ 下有 wav 文件才能听到
4. 皮肤需要 assets/skins/ 下有皮肤目录才能切换
5. AI 对话需要配置 config/ai_config.json 中的 API 密钥
6. 不要修改 gesture.py、launcher.py、generate_sprites.py
