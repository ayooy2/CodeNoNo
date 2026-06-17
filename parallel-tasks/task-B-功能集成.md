# Task B: 音效 + 皮肤集成

## 📋 任务信息

| 项目 | 内容 |
|------|------|
| **任务ID** | Task-B |
| **任务名称** | 音效系统 + 皮肤系统集成 |
| **负责文件** | `main.py`（集成部分）+ `sound_manager.py` + `skin_manager.py` + `config.json` |
| **预计时间** | 30-45 分钟 |
| **前置依赖** | 无 |
| **并行风险** | ⚠️ 与任务A/D共享 main.py，需用注释标记区域 |

## 🎯 目标

1. 集成 SoundManager 到 main.py
2. 集成 SkinManager 到 main.py
3. 在交互时播放音效
4. 支持皮肤切换

## 📁 可修改的文件

```
✅ main.py — 只能修改以下方法/区域：
   - __init__()       → 添加初始化代码
   - load_movies()    → 集成皮肤管理
   - 新增方法         → 音效播放封装
   
✅ sound_manager.py  → 可优化
✅ skin_manager.py   → 可优化
✅ config.json       → 添加音效/皮肤配置
❌ 其他文件 — 不可碰
```

## 🔧 具体实现步骤

### 步骤1: 在 main.py 中导入模块

在文件顶部添加导入：

```python
# >>> TASK-B: 导入模块 START <<<
from sound_manager import SoundManager
from skin_manager import SkinManager
# >>> TASK-B: 导入模块 END <<<
```

### 步骤2: 在 __init__ 中初始化管理器

在 `CodeNoNo.__init__()` 中，`self.bubble = ChatBubble()` 之后添加：

```python
# >>> TASK-B: 初始化管理器 START <<<
# 初始化音效管理器
self.sound = SoundManager(self.base_path / "assets")

# 初始化皮肤管理器
self.skin_mgr = SkinManager(self.base_path / "assets")
# >>> TASK-B: 初始化管理器 END <<<
```

### 步骤3: 封装音效播放方法

在 `CodeNoNo` 类中添加新方法：

```python
# >>> TASK-B: 音效播放封装 START <<<
def play_sound(self, sound_name):
    """播放音效的封装方法"""
    if hasattr(self, 'sound') and self.sound:
        self.sound.play(sound_name)
# >>> TASK-B: 音效播放封装 END <<<
```

### 步骤4: 在交互点添加音效

修改以下方法，添加音效调用：

```python
# 在 on_click() 方法中
def on_click(self):
    self.set_state("jumping")
    self.play_sound("click")  # <<< TASK-B: 添加点击音效
    QTimer.singleShot(2000, lambda: self.set_state("idle"))

# 在 on_gesture_called() 方法中
def on_gesture_called(self):
    """收到手势召唤：跑到屏幕中上方"""
    if self._gesture_calling:
        return
    self._gesture_calling = True
    self._is_playing_action = False
    self.play_sound("greeting")  # <<< TASK-B: 添加手势召唤音效
    
    # ... 其余代码不变 ...

# 在 mouseReleaseEvent() 中拖拽结束时
def mouseReleaseEvent(self, event):
    if event.button() == Qt.RightButton:
        if self._right_dragging:
            self._right_dragging = False
            self.check_hidden()
            self.set_state("idle")
            self.play_sound("drop")  # <<< TASK-B: 添加放下音效
        else:
            self.show_menu(event.globalPos())
        self._right_drag_start = None
        event.accept()
    # ... 其余代码不变 ...
```

### 步骤5: 集成皮肤管理器

修改 `load_movies()` 方法：

```python
# >>> TASK-B: 皮肤集成 START <<<
def load_movies(self):
    """加载动画，支持皮肤切换"""
    # 先尝试加载当前皮肤的动画
    if hasattr(self, 'skin_mgr') and self.skin_mgr:
        # 获取当前皮肤的动画路径
        current_skin = self.skin_mgr.get_current_skin()
        if current_skin:
            animations = current_skin.load_animations()
            for state_name, gif_path in animations.items():
                if state_name in STATES:
                    movie = QMovie(gif_path)
                    movie.setScaledSize(QSize(self.pet_w, self.pet_h))
                    movie.frameChanged.connect(lambda f, s=state_name: self.on_frame_changed(s, f))
                    self.movies[state_name] = movie
            return
    
    # 回退到默认动画
    for state_name, info in STATES.items():
        gif_file = self.gif_path / info["gif"]
        if gif_file.exists():
            movie = QMovie(str(gif_file))
            movie.setScaledSize(QSize(self.pet_w, self.pet_h))
            movie.frameChanged.connect(lambda f, s=state_name: self.on_frame_changed(s, f))
            self.movies[state_name] = movie
# >>> TASK-B: 皮肤集成 END <<<
```

### 步骤6: 添加皮肤切换方法

```python
# >>> TASK-B: 皮肤切换方法 START <<<
def change_skin(self, skin_id):
    """切换皮肤"""
    if hasattr(self, 'skin_mgr') and self.skin_mgr:
        if self.skin_mgr.set_current_skin(skin_id):
            # 重新加载动画
            self.movies.clear()
            self.load_movies()
            # 恢复当前状态
            self.set_state(self.current_state)
            return True
    return False

def get_skin_list(self):
    """获取可用皮肤列表"""
    if hasattr(self, 'skin_mgr') and self.skin_mgr:
        return self.skin_mgr.get_skin_list()
    return []
# >>> TASK-B: 皮肤切换方法 END <<<
```

### 步骤7: 更新 config.json

添加音效和皮肤配置：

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
    "animations": {
        "idle": "idle.gif",
        "walk": "walk.gif",
        "sleep": "sleep.gif",
        "play": "play.gif",
        "eat": "eat.gif",
        "happy": "happy.gif",
        "sad": "sad.gif",
        "angry": "angry.gif",
        "think": "think.gif",
        "wave": "wave.gif"
    },
    "stats": {
        "happiness": 80,
        "energy": 100,
        "hunger": 50
    },
    "timers": {
        "state_change": 5000,
        "stats_update": 30000,
        "move_check": 100,
        "talk_interval": 15000
    }
}
```

## 🧪 测试检查清单

- [ ] 程序能正常启动
- [ ] 点击时有音效播放
- [ ] 手势召唤时有音效
- [ ] 拖拽放下时有音效
- [ ] 皮肤切换功能正常
- [ ] 音效开关配置生效
- [ ] 没有导入错误
- [ ] 不影响其他功能

## ⚠️ 注意事项

1. **音效文件检查** — 确保 `assets/sounds/` 目录下有对应WAV文件
2. **皮肤目录检查** — 确保 `assets/skins/` 目录存在
3. **优雅降级** — 如果音效/皮肤模块不可用，程序应该正常运行
4. **用注释标记区域** — `>>> TASK-B: xxx START <<<` 和 `>>> TASK-B: xxx END <<<`
5. **不要碰视觉代码** — 那是任务A的职责

## 📝 提交规范

```
[Task-B] 简短描述

示例：
[Task-B] 集成 SoundManager
[Task-B] 添加点击音效
[Task-B] 集成 SkinManager
[Task-B] 支持皮肤切换
```

---

*任务版本: v1.0*
*创建时间: 2026-06-17*
*终端: 终端B（功能集成专用）*
