# CodeNoNo 桌宠项目

## 项目概述
基于 Dqd02/CodeX_Pet_NoNo 的桌面宠物，Python + PyQt5 实现。

## 技术栈
- Python 3.10 + PyQt5
- OpenCV（手势识别）
- Pillow（动画生成备用）

## 核心文件
- `main.py` — 主程序（窗口、动画、拖拽、遮挡、气泡、手势集成）
- `gesture.py` — 手势识别模块（QThread，OpenCV 肤色+凸缺陷）
- `project.html` — 项目进度看板

## 开发规则

### 必须遵守
1. **每次做出改动后，必须同步更新 `project.html`**：
   - 更新统计数字（动画数、功能数、代码行数）
   - 更新进度百分比
   - 更新功能清单状态（完成/待做）
   - 添加新的更新日志条目（时间 + 标签 + 标题 + 描述）
   - 如有新文件，更新文件结构部分

2. 更新日志标签规范：
   - `lt-new` — 新增功能
   - `lt-fix` — 修复问题
   - `lt-opt` — 优化改进
   - `lt-ref` — 重构

3. 代码风格：
   - 单文件优先，不拆分过多模块
   - 注释用中文
   - 变量命名用下划线风格

### 动画资源
- 位置：`assets/images/`，GIF 格式
- 来源：Dqd02/CodeX_Pet_NoNo 项目
- 9 种状态：idle / walk / angry / wave / play / sad / think / happy / eat

### 手势识别
- 模块：`gesture.py`
- 技术：YOLOv8 检测 person 区域 → 裁剪上半身 → OpenCV 凸缺陷分析
- 依赖：ultralytics（YOLOv8）、opencv-python
- 触发序列：张开手（连续3帧）→ 握拳（连续3帧）
- 触发后：桌宠移动到屏幕中上方
- fallback：YOLO 不可用时退回到纯肤色检测

### 已安装 Skills
- `deploy-to-vercel` — 部署到 Vercel
- `find-skills` — 搜索和安装 skills
- `hand-gesture-recognition` — 手势识别参考
