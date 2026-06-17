# Task D: 设置界面集成

## 📋 任务信息

| 项目 | 内容 |
|------|------|
| **任务ID** | Task-D |
| **任务名称** | 设置界面集成 + 项目看板更新 |
| **负责文件** | `main.py`（菜单部分）+ `settings_dialog.py` + `project.html` |
| **预计时间** | 30-45 分钟 |
| **前置依赖** | 无 |
| **并行风险** | ⚠️ 与任务A/B共享 main.py，需用注释标记区域 |

## 🎯 目标

1. 在右键菜单中添加"设置"选项
2. 集成 SettingsDialog 到 main.py
3. 应用设置变更
4. 更新 project.html 看板

## 📁 可修改的文件

```
✅ main.py — 只能修改以下方法/区域：
   - __init__()       → 添加设置初始化
   - show_menu()      → 添加设置菜单项
   - 新增方法         → 打开设置对话框
   
✅ settings_dialog.py → 可优化
✅ project.html       → 更新进度和日志
❌ 其他文件 — 不可碰
```

## 🔧 具体实现步骤

### 步骤1: 在 main.py 中导入模块

在文件顶部添加导入：

```python
# >>> TASK-D: 导入模块 START <<<
from settings_dialog import SettingsDialog
# >>> TASK-D: 导入模块 END <<<
```

### 步骤2: 在 __init__ 中初始化设置相关变量

在 `CodeNoNo.__init__()` 中添加：

```python
# >>> TASK-D: 设置初始化 START <<<
# 加载配置
self.config = self._load_config()

# 设置对话框（延迟初始化）
self.settings_dlg = None
# >>> TASK-D: 设置初始化 END <<<
```

### 步骤3: 添加配置加载方法

```python
# >>> TASK-D: 配置管理 START <<<
def _load_config(self):
    """加载配置文件"""
    config_path = self.base_path / "config.json"
    default_config = {
        "pet_name": "超能NoNo",
        "sound_enabled": True,
        "sound_volume": 0.5,
        "current_skin": "default",
        "opacity": 100
    }
    
    if config_path.exists():
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                default_config.update(config)
        except Exception as e:
            print(f"[Config] 加载失败: {e}")
    
    return default_config

def _save_config(self):
    """保存配置文件"""
    config_path = self.base_path / "config.json"
    try:
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"[Config] 保存失败: {e}")
# >>> TASK-D: 配置管理 END <<<
```

### 步骤4: 添加设置对话框方法

```python
# >>> TASK-D: 设置对话框 START <<<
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
    self.settings_dlg.activateWindow()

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
    
    print("[Settings] 设置已保存")

def _on_skin_changed(self, skin_id):
    """皮肤变更回调"""
    if hasattr(self, 'skin_mgr') and self.skin_mgr:
        if self.skin_mgr.set_current_skin(skin_id):
            # 重新加载动画
            self.movies.clear()
            self.load_movies()
            self.set_state(self.current_state)
            print(f"[Skin] 切换到皮肤: {skin_id}")
# >>> TASK-D: 设置对话框 END <<<
```

### 步骤5: 修改右键菜单

在 `show_menu()` 方法中添加设置选项：

```python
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

    say_action = QAction("说话（测试）", self)
    say_action.triggered.connect(lambda: self.show_chat(random.choice(TEST_MESSAGES)))
    menu.addAction(say_action)

    menu.addSeparator()

    for state_name, info in STATES.items():
        action = QAction(f"{info['desc']} ({state_name})", self)
        action.triggered.connect(lambda checked, s=state_name: self.set_state(s))
        menu.addAction(action)

    # >>> TASK-D: 添加设置菜单项 START <<<
    menu.addSeparator()
    
    settings_action = QAction("⚙️ 设置", self)
    settings_action.triggered.connect(self.open_settings)
    menu.addAction(settings_action)
    # >>> TASK-D: 添加设置菜单项 END <<<

    menu.addSeparator()

    quit_action = QAction("退出", self)
    quit_action.triggered.connect(self.quit_app)
    menu.addAction(quit_action)

    menu.exec_(pos)
```

### 步骤6: 更新 project.html

在 `project.html` 的更新日志部分添加新条目：

```html
<!-- 在日志列表的最前面添加 -->
<div class="log-entry">
  <div class="log-time">06-17<br>14:00</div>
  <div class="log-body">
    <h3><span class="log-tag lt-new">新增</span>并行开发架构文档</h3>
    <p>创建 parallel-tasks/ 目录，包含架构总览和4个任务文档。
       支持多终端并行开发，避免文件冲突。</p>
  </div>
</div>

<!-- 更新统计数字 -->
<!-- 动画数: 9 → 9 (不变) -->
<!-- 功能数: 13 → 16 (新增3个) -->
<!-- 代码行数: ~420 → ~800 (新增模块) -->
<!-- 进度: 65% → 75% -->
```

更新统计数据：

```html
<div class="stats">
  <div class="stat">
    <div class="stat-num">9</div>
    <div class="stat-label">动画状态</div>
  </div>
  <div class="stat">
    <div class="stat-num">16</div>  <!-- 从13改为16 -->
    <div class="stat-label">已实现功能</div>
  </div>
  <div class="stat">
    <div class="stat-num">~800</div>  <!-- 从~420改为~800 -->
    <div class="stat-label">代码行数</div>
  </div>
  <div class="stat">
    <div class="stat-num">5</div>  <!-- 从1改为5 -->
    <div class="stat-label">核心文件</div>
  </div>
</div>
```

更新进度条：

```html
<div class="progress-card">
  <div class="progress-row">
    <span>总体进度</span>
    <span>75%</span>  <!-- 从65%改为75% -->
  </div>
  <div class="bar-track">
    <div class="bar-fill" style="width:75%"></div>  <!-- 从65%改为75% -->
  </div>
</div>
```

在功能清单表格中添加新行：

```html
<tr><td>音效系统</td><td>SoundManager + 配置</td><td><span class="tag tag-done">✓ 完成</span></td></tr>
<tr><td>皮肤切换</td><td>SkinManager + 配置</td><td><span class="tag tag-done">✓ 完成</span></td></tr>
<tr><td>设置界面</td><td>SettingsDialog 集成</td><td><span class="tag tag-done">✓ 完成</span></td></tr>
<tr><td>AI 对话</td><td>待集成</td><td><span class="tag tag-todo">待做</span></td></tr>
```

## 🧪 测试检查清单

- [ ] 程序能正常启动
- [ ] 右键菜单中有"设置"选项
- [ ] 点击设置能打开对话框
- [ ] 设置变更能保存到 config.json
- [ ] 透明度设置生效
- [ ] 音效设置生效
- [ ] 皮肤切换生效
- [ ] project.html 更新正确
- [ ] 不影响其他功能

## ⚠️ 注意事项

1. **只改菜单和配置** — 不要碰视觉效果和功能逻辑
2. **用注释标记区域** — `>>> TASK-D: xxx START <<<` 和 `>>> TASK-D: xxx END <<<`
3. **优雅降级** — 如果模块不可用，菜单项应该灰掉或隐藏
4. **配置同步** — 确保 config.json 和内存中的配置一致
5. **project.html** — 确保更新统计数据和日志

## 📝 提交规范

```
[Task-D] 简短描述

示例：
[Task-D] 添加设置菜单项
[Task-D] 集成 SettingsDialog
[Task-D] 更新项目看板
```

---

*任务版本: v1.0*
*创建时间: 2026-06-17*
*终端: 终端D（设置集成 + 文档更新专用）*
