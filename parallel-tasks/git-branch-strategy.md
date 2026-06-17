# Git 分支策略

## 🌿 分支结构

```
main (稳定版)
  │
  ├── task-A-质感升级
  │     └── 修改: main.py (视觉部分)
  │     └── 修改: assets/images/
  │
  ├── task-B-功能集成
  │     └── 修改: main.py (集成部分)
  │     └── 修改: sound_manager.py
  │     └── 修改: skin_manager.py
  │     └── 修改: config.json
  │
  ├── task-C-AI对话
  │     └── 新建: ai_chat.py (独立文件)
  │
  └── task-D-设置集成
        └── 修改: main.py (菜单部分)
        └── 修改: settings_dialog.py
        └── 修改: project.html
```

## 🚀 创建分支

```bash
# 初始化 Git（如果还没有）
cd "E:/Aup/desktop pet"
git init
git add .
git commit -m "Initial commit: CodeNoNo v2.0"

# 创建任务分支
git checkout -b task-A-质感升级
git checkout main

git checkout -b task-B-功能集成
git checkout main

git checkout -b task-C-AI对话
git checkout main

git checkout -b task-D-设置集成
git checkout main
```

## 📝 提交规范

### 提交格式

```
[Task-X] 简短描述

详细说明（可选）
```

### 示例

```bash
# Task A
git commit -m "[Task-A] 添加窗口阴影效果"
git commit -m "[Task-A] 优化气泡渐变样式"
git commit -m "[Task-A] 添加鼠标悬停反馈"

# Task B
git commit -m "[Task-B] 集成 SoundManager"
git commit -m "[Task-B] 添加点击音效"
git commit -m "[Task-B] 集成 SkinManager"

# Task C
git commit -m "[Task-C] 创建 AIChat 基础框架"
git commit -m "[Task-C] 实现 OpenAI API 调用"
git commit -m "[Task-C] 添加本地回退方案"

# Task D
git commit -m "[Task-D] 添加设置菜单项"
git commit -m "[Task-D] 集成 SettingsDialog"
git commit -m "[Task-D] 更新项目看板"
```

## 🔄 合并流程

### 步骤1: 合并 Task-C（独立文件，零冲突）

```bash
git checkout main
git merge task-C-AI对话 --no-ff -m "合并 Task-C: AI对话模块"

# 如果有冲突（不应该有）
# 解决冲突后
git add .
git commit -m "解决 Task-C 合并冲突"
```

### 步骤2: 合并 Task-B

```bash
git checkout main
git merge task-B-功能集成 --no-ff -m "合并 Task-B: 音效+皮肤集成"

# 检查冲突
# main.py 中应该有 >>> TASK-B 标记
# 按照标记区域合并

# 解决冲突后
git add .
git commit -m "解决 Task-B 合并冲突"
```

### 步骤3: 合并 Task-D

```bash
git checkout main
git merge task-D-设置集成 --no-ff -m "合并 Task-D: 设置界面集成"

# 检查冲突
# main.py 中应该有 >>> TASK-D 标记
# 按照标记区域合并

# 解决冲突后
git add .
git commit -m "解决 Task-D 合并冲突"
```

### 步骤4: 合并 Task-A（最后）

```bash
git checkout main
git merge task-A-质感升级 --no-ff -m "合并 Task-A: 质感升级"

# 检查冲突
# main.py 中应该有 >>> TASK-A 标记
# 按照标记区域合并

# 解决冲突后
git add .
git commit -m "解决 Task-A 合并冲突"
```

### 步骤5: 最终提交

```bash
git add .
git commit -m "[Final] 完成并行开发合并

- Task-A: 质感升级（阴影、悬停、气泡、过渡）
- Task-B: 音效 + 皮肤集成
- Task-C: AI对话模块
- Task-D: 设置界面集成

所有功能已测试通过。"

# 打标签
git tag -a v3.0 -m "CodeNoNo v3.0 - 并行开发完成"
```

## ⚠️ 冲突解决

### 查看冲突

```bash
# 查看哪些文件有冲突
git status

# 查看冲突内容
git diff
```

### 解决冲突

```bash
# 编辑冲突文件
# 找到 <<<<<<< HEAD 和 >>>>>>> 标记
# 按照注释标记区域合并

# 标记冲突已解决
git add <冲突文件>

# 继续合并
git commit -m "解决冲突"
```

### 放弃合并

```bash
# 如果合并太复杂，可以放弃
git merge --abort
```

## 🧪 测试检查点

### 每个分支完成后

```bash
# 切换到分支
git checkout task-X-XXX

# 测试程序
python main.py

# 提交测试结果
git add .
git commit -m "[Task-X] 测试通过"
```

### 合并后测试

```bash
# 切换到主分支
git checkout main

# 测试程序
python main.py

# 如果有问题，回滚
git reset --hard HEAD~1
```

## 📊 分支管理命令

### 查看分支

```bash
# 查看所有分支
git branch -a

# 查看分支状态
git branch -v
```

### 删除分支

```bash
# 删除已合并的分支
git branch -d task-A-质感升级
git branch -d task-B-功能集成
git branch -d task-C-AI对话
git branch -d task-D-设置集成

# 强制删除未合并的分支
git branch -D task-A-质感升级
```

### 查看历史

```bash
# 查看提交历史
git log --oneline --graph

# 查看某个分支的历史
git log --oneline task-A-质感升级

# 查看某个文件的历史
git log --oneline main.py
```

## 🆘 紧急回滚

### 回滚到合并前

```bash
# 查看提交历史
git log --oneline

# 回滚到指定提交
git reset --hard <commit-hash>

# 强制推送（如果使用远程仓库）
git push --force
```

### 回滚单个文件

```bash
# 回滚 main.py 到合并前
git checkout HEAD~1 -- main.py

# 提交回滚
git add main.py
git commit -m "回滚 main.py 到合并前状态"
```

---

*分支策略版本: v1.0*
*创建时间: 2026-06-17*
