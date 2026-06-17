# 合并指南

## 📋 合并顺序

```
必须按照以下顺序合并，否则会有冲突：

1. Task-C (ai_chat.py)
   ↓ 完全独立，零冲突
   
2. Task-B (音效 + 皮肤集成)
   ↓ 修改 main.py 初始化部分
   
3. Task-D (设置集成)
   ↓ 修改 main.py 菜单部分
   
4. Task-A (质感升级)
   ↓ 修改 main.py 视觉部分
   
5. 最终测试 + 提交
```

## 🔧 合并步骤

### 步骤1: 合并 Task-C

```bash
# Task-C 创建了独立文件，直接复制即可
# 不需要合并，只需要确认文件存在

# 检查文件
ls -la ai_chat.py

# 如果文件存在，跳过这步
```

### 步骤2: 合并 Task-B

```bash
# Task-B 修改了以下内容：
# - main.py: 导入 + 初始化 + 音效方法 + 皮肤集成
# - sound_manager.py: 可能有优化
# - skin_manager.py: 可能有优化
# - config.json: 添加新配置

# 合并策略：
# 1. 查看 Task-B 的 main.py 修改
# 2. 将修改复制到对应的注释标记区域
# 3. 测试音效和皮肤功能

# 检查冲突
git diff main.py
```

**手动合并检查点：**
- [ ] 导入语句在文件顶部
- [ ] 初始化代码在 `__init__()` 的 `>>> TASK-B` 区域
- [ ] 音效方法在 `>>> TASK-B` 区域
- [ ] 皮肤集成在 `load_movies()` 方法
- [ ] config.json 有新配置项

### 步骤3: 合并 Task-D

```bash
# Task-D 修改了以下内容：
# - main.py: 导入 + 初始化 + 设置方法 + 菜单
# - settings_dialog.py: 可能有优化
# - project.html: 更新统计数据和日志

# 合并策略：
# 1. 查看 Task-D 的 main.py 修改
# 2. 将修改复制到对应的注释标记区域
# 3. 测试设置功能
# 4. 检查 project.html 更新

# 检查冲突
git diff main.py
git diff project.html
```

**手动合并检查点：**
- [ ] 导入语句在文件顶部
- [ ] 配置加载方法在 `>>> TASK-D` 区域
- [ ] 设置对话框方法在 `>>> TASK-D` 区域
- [ ] 菜单项在 `show_menu()` 方法
- [ ] project.html 统计数字已更新
- [ ] project.html 日志已添加

### 步骤4: 合并 Task-A

```bash
# Task-A 修改了以下内容：
# - main.py: 视觉效果（阴影、悬停、气泡、过渡）

# 合并策略：
# 1. 查看 Task-A 的 main.py 修改
# 2. 将修改复制到对应的注释标记区域
# 3. 测试视觉效果

# 检查冲突
git diff main.py
```

**手动合并检查点：**
- [ ] 窗口阴影代码在 `>>> TASK-A` 区域
- [ ] 悬停效果代码在 `>>> TASK-A` 区域
- [ ] 气泡样式代码在 `>>> TASK-A` 区域
- [ ] 动画过渡代码在 `>>> TASK-A` 区域

## ⚠️ 冲突解决

### 常见冲突场景

**场景1: 多个任务都修改了 `__init__()`**
```
解决方法：
- Task-B 的代码放在 `>>> TASK-B` 区域
- Task-D 的代码放在 `>>> TASK-D` 区域
- Task-A 的代码放在 `>>> TASK-A` 区域
- 按顺序排列：B → D → A
```

**场景2: 导入语句冲突**
```
解决方法：
- 将所有导入语句合并到文件顶部
- 按模块分组：标准库 → 第三方库 → 本地模块
- 删除重复的导入
```

**场景3: 方法名冲突**
```
解决方法：
- 检查是否有同名方法
- 重命名冲突的方法
- 更新所有调用点
```

### 冲突检查脚本

创建 `check-conflicts.sh`：

```bash
#!/bin/bash

echo "=== 检查 main.py 冲突标记 ==="
grep -n "<<<" main.py
grep -n ">>>" main.py

echo ""
echo "=== 检查重复导入 ==="
grep "^from" main.py | sort | uniq -d

echo ""
echo "=== 检查重复方法定义 ==="
grep "def " main.py | sort | uniq -d
```

## 🧪 最终测试清单

### 功能测试

- [ ] 程序能正常启动
- [ ] 所有动画正常播放
- [ ] 拖拽功能正常
- [ ] 点击功能正常
- [ ] 右键菜单正常
- [ ] 手势识别正常

### 新功能测试

- [ ] 音效播放正常
- [ ] 皮肤切换正常
- [ ] 设置界面正常
- [ ] 配置保存/加载正常
- [ ] AI对话正常（如果配置了API）

### 视觉效果测试

- [ ] 窗口阴影显示
- [ ] 鼠标悬停效果
- [ ] 气泡样式美观
- [ ] 动画过渡流畅

### 性能测试

- [ ] CPU占用正常（<10%）
- [ ] 内存占用正常（<100MB）
- [ ] 没有明显的卡顿
- [ ] 程序能正常退出

## 📝 最终提交

```bash
# 1. 确认所有功能正常
python main.py  # 手动测试

# 2. 检查所有文件
git status

# 3. 添加所有文件
git add .

# 4. 提交
git commit -m "[Final] 完成并行开发合并

- Task-A: 质感升级（阴影、悬停、气泡、过渡）
- Task-B: 音效 + 皮肤集成
- Task-C: AI对话模块
- Task-D: 设置界面集成

所有功能已测试通过。"

# 5. 推送（如果使用远程仓库）
git push origin main
```

## 📊 合并后文件结构

```
desktop pet/
├── main.py              # 主程序（~600行）
├── gesture.py           # 手势识别
├── ai_chat.py           # AI对话（新增）
├── sound_manager.py     # 音效管理
├── skin_manager.py      # 皮肤管理
├── settings_dialog.py   # 设置对话框
├── launcher.py          # 调试启动器
├── generate_sprites.py  # 动画生成器
├── config.json          # 配置文件
├── project.html         # 项目看板
├── requirements.txt     # 依赖文件
├── build.bat            # 打包脚本
├── start.bat            # 启动脚本
├── parallel-tasks/      # 并行开发文档
│   ├── 00-architecture-overview.md
│   ├── 01-merge-guide.md
│   ├── task-A-质感升级.md
│   ├── task-B-功能集成.md
│   ├── task-C-AI对话.md
│   └── task-D-设置集成.md
├── assets/
│   ├── images/          # 动画资源
│   ├── sounds/          # 音效文件
│   └── skins/           # 皮肤文件
├── config/
│   └── ai_config.json   # AI配置（新增）
└── data/
    └── memory.json      # 记忆数据
```

---

*合并指南版本: v1.0*
*创建时间: 2026-06-17*
