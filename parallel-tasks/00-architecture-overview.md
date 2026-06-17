# CodeNoNo 并行开发架构总览

## 项目状态

**当前版本：** v2.0（基础框架已完成）
**目标：** 通过并行开发快速完成质感升级 + 功能集成 + AI对话

## 文件所有权分配

```
┌─────────────────────────────────────────────────────────────┐
│                    文件所有权矩阵                            │
├─────────────────────────────────────────────────────────────┤
│  文件                    │ 任务A │ 任务B │ 任务C │ 任务D   │
│─────────────────────────────────────────────────────────────│
│  main.py                 │  🔒   │  🔒   │  ❌   │  🔒    │
│  gesture.py              │  ❌   │  ❌   │  ❌   │  ❌    │
│  sound_manager.py        │  ❌   │  🔒   │  ❌   │  ❌    │
│  skin_manager.py         │  ❌   │  🔒   │  ❌   │  ❌    │
│  settings_dialog.py      │  ❌   │  ❌   │  ❌   │  🔒    │
│  ai_chat.py (新建)       │  ❌   │  ❌   │  🔒   │  ❌    │
│  assets/images/*.gif     │  🔒   │  ❌   │  ❌   │  ❌    │
│  assets/sounds/*.wav     │  ❌   │  🔒   │  ❌   │  ❌    │
│  assets/skins/           │  ❌   │  🔒   │  ❌   │  ❌    │
│  config.json             │  ❌   │  🔒   │  ❌   │  ❌    │
│  project.html            │  ❌   │  ❌   │  ❌   │  🔒    │
└─────────────────────────────────────────────────────────────┘

图例：🔒 = 可修改  ❌ = 不可碰
```

## Git 分支策略

```
main (稳定版)
  │
  ├── task-A-质感升级
  │     └── 只改 main.py 视觉部分 + assets/images/
  │
  ├── task-B-功能集成
  │     └── 改 main.py import/调用 + sound_manager + skin_manager
  │
  ├── task-C-AI对话
  │     └── 新建 ai_chat.py（独立文件，不碰 main.py）
  │
  └── task-D-设置集成
        └── 改 main.py 右键菜单 + project.html
```

## 合并顺序

```
1. task-C (无冲突，独立文件)
   ↓
2. task-B (改 main.py，需审查)
   ↓
3. task-D (改 main.py，需审查)
   ↓
4. task-A (改 main.py 视觉部分，最后合并)
   ↓
5. 最终测试 + 提交
```

## 接口契约

### main.py 需要暴露的接口

```python
# 任务B 需要在 main.py 中添加的初始化代码位置
# 在 __init__ 方法的末尾、show() 之前插入

class CodeNoNo(QWidget):
    def __init__(self):
        # ... 现有代码 ...
        
        # === 任务B 插入点 START ===
        # 初始化音效
        self.sound = None
        # 初始化皮肤
        self.skin_mgr = None
        # === 任务B 插入点 END ===
        
        # === 任务D 插入点 START ===
        # 设置对话框
        self.settings_dlg = None
        # === 任务D 插入点 END ===
```

### ai_chat.py 接口规范

```python
# 任务C 需要实现的接口
class AIChat:
    def __init__(self, api_key: str = None):
        """初始化 AI 聊天模块"""
        pass
    
    def chat(self, message: str) -> str:
        """发送消息，返回回复"""
        pass
    
    def set_context(self, context: dict):
        """设置对话上下文（宠物状态等）"""
        pass
    
    def is_available(self) -> bool:
        """检查 AI 是否可用"""
        pass
```

## 冲突预防规则

### 规则1: main.py 修改区域隔离

```python
# 任务A 只改这些方法：
# - paintEvent()     → 添加视觉效果
# - set_state()      → 添加动画过渡
# - init_ui()        → 添加阴影/光晕

# 任务B 只改这些方法：
# - __init__()       → 添加初始化代码
# - load_movies()    → 集成皮肤管理
# - 新增方法         → 音效播放封装

# 任务D 只改这些方法：
# - show_menu()      → 添加设置选项
# - 新增方法         → 打开设置对话框
```

### 规则2: 不同区域用注释标记

```python
# 在 main.py 中，每个任务的修改区域用明确的注释标记：

# >>> TASK-A: 质感效果 START <<<
# ... 任务A的代码 ...
# >>> TASK-A: 质感效果 END <<<

# >>> TASK-B: 功能集成 START <<<
# ... 任务B的代码 ...
# >>> TASK-B: 功能集成 END <<<
```

### 规则3: 提交规范

```
每个任务的提交格式：
[Task-X] 简短描述

示例：
[Task-A] 添加窗口阴影效果
[Task-B] 集成 SoundManager
[Task-C] 创建 AIChat 基础框架
[Task-D] 添加设置菜单项
```

## 测试检查清单

### 合并前测试（每个任务完成后）

- [ ] 程序能正常启动
- [ ] 没有导入错误
- [ ] 新功能正常工作
- [ ] 没有破坏现有功能
- [ ] 代码风格一致

### 最终合并后测试

- [ ] 所有动画正常播放
- [ ] 拖拽、点击正常
- [ ] 音效正常播放
- [ ] 皮肤切换正常
- [ ] 设置界面正常
- [ ] AI对话正常（如果配置了API）
- [ ] 手势识别正常
- [ ] 没有内存泄漏
- [ ] 程序能正常退出

---

## ⚠️ 重要提醒

1. **main.py 是共享文件** — 任务A/B/D都会修改，必须用注释标记区域
2. **任务C完全独立** — 新建文件，零冲突风险
3. **合并顺序很重要** — C → B → D → A
4. **每个任务完成后先测试** — 不要等最后才测试
5. **有问题立即沟通** — 不要自己硬改

---

*文档版本: v1.0*
*创建时间: 2026-06-17*
