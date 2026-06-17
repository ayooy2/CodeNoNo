# Task A: 质感升级

## 📋 任务信息

| 项目 | 内容 |
|------|------|
| **任务ID** | Task-A |
| **任务名称** | 质感升级 |
| **负责文件** | `main.py`（视觉部分）+ `assets/images/` |
| **预计时间** | 1-2 小时 |
| **前置依赖** | 无 |
| **并行风险** | ⚠️ 与任务B/D共享 main.py，需用注释标记区域 |

## 🎯 目标

1. 添加窗口阴影效果
2. 优化动画过渡效果
3. 添加悬停/点击视觉反馈
4. 改进气泡样式
5. 替换/优化动画资源

## 📁 可修改的文件

```
✅ main.py — 只能修改以下方法/区域：
   - paintEvent()
   - set_state()
   - init_ui()
   - ChatBubble 类
   
✅ assets/images/ — 可替换动画GIF
❌ 其他文件 — 不可碰
```

## 🔧 具体实现步骤

### 步骤1: 添加窗口阴影

在 `CodeNoNo.__init__()` 中的 `init_ui()` 之后添加：

```python
# >>> TASK-A: 窗口阴影 START <<<
from PyQt5.QtWidgets import QGraphicsDropShadowEffect

def _init_shadow(self):
    """初始化窗口阴影效果"""
    shadow = QGraphicsDropShadowEffect(self)
    shadow.setBlurRadius(15)
    shadow.setColor(QColor(0, 0, 0, 80))
    shadow.setOffset(3, 3)
    self.setGraphicsEffect(shadow)
# >>> TASK-A: 窗口阴影 END <<<
```

### 步骤2: 添加悬停效果

在 `CodeNoNo` 类中添加：

```python
# >>> TASK-A: 悬停效果 START <<<
def enterEvent(self, event):
    """鼠标进入时的视觉反馈"""
    self.setCursor(Qt.PointingHandCursor)
    # 可选：轻微放大效果
    self.pet_w = 100
    self.pet_h = 108
    self.resize(self.pet_w, self.pet_h)
    if self.current_movie:
        self.current_movie.setScaledSize(QSize(self.pet_w, self.pet_h))

def leaveEvent(self, event):
    """鼠标离开时恢复"""
    self.setCursor(Qt.ArrowCursor)
    self.pet_w = 96
    self.pet_h = 104
    self.resize(self.pet_w, self.pet_h)
    if self.current_movie:
        self.current_movie.setScaledSize(QSize(self.pet_w, self.pet_h))
# >>> TASK-A: 悬停效果 END <<<
```

### 步骤3: 优化气泡样式

修改 `ChatBubble.paintEvent()` 方法：

```python
# >>> TASK-A: 气泡样式优化 START <<<
def paintEvent(self, event):
    if not self.message:
        return
    painter = QPainter(self)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setOpacity(self.opacity)
    w, h = self.width(), self.height()

    # 气泡背景 - 渐变效果
    from PyQt5.QtGui import QRadialGradient
    gradient = QRadialGradient(w/2, h/2, max(w, h)/2)
    gradient.setColorAt(0, QColor(40, 40, 40, 240))
    gradient.setColorAt(1, QColor(25, 25, 25, 220))
    
    painter.setBrush(gradient)
    painter.setPen(QPen(QColor(64, 202, 255, 180), 1.5))
    painter.drawRoundedRect(QRect(0, 0, w, h), 10, 10)

    # 三角形指示器
    if self.direction == "top":
        tri = QPolygon([QPoint(w//2-6, h), QPoint(w//2+6, h), QPoint(w//2, h+10)])
    elif self.direction == "right":
        tri = QPolygon([QPoint(0, h//2-6), QPoint(0, h//2+6), QPoint(-10, h//2)])
    else:
        tri = QPolygon([QPoint(w, h//2-6), QPoint(w, h//2+6), QPoint(w+10, h//2)])

    painter.drawPolygon(tri)
    
    # 文字 - 带阴影效果
    painter.setPen(QColor(0, 0, 0, 100))
    painter.setFont(QFont("Microsoft YaHei", 10))
    painter.drawText(QRect(1, 1, w, h), Qt.AlignCenter, self.message)
    
    painter.setPen(QColor(236, 246, 255))
    painter.drawText(QRect(0, 0, w, h), Qt.AlignCenter, self.message)
    painter.end()
# >>> TASK-A: 气泡样式优化 END <<<
```

### 步骤4: 动画过渡效果

修改 `set_state()` 方法，添加淡入淡出：

```python
# >>> TASK-A: 动画过渡 START <<<
def set_state(self, state_name, track_play=False):
    if state_name not in self.movies:
        return
    if self.current_state == state_name and self.current_movie and self.current_movie.state() == QMovie.Running:
        return
    if self.current_movie:
        self.current_movie.stop()

    self.current_state = state_name
    self.current_movie = self.movies[state_name]
    self.label.setMovie(self.current_movie)
    self.current_movie.start()

    if track_play:
        self._play_count = 0
        self._is_playing_action = True
    elif state_name == "idle":
        self._play_count = 0
        self._is_playing_action = False
    
    # 添加：状态切换时的微小动画效果
    self._animate_state_change()
# >>> TASK-A: 动画过渡 END <<<

def _animate_state_change(self):
    """状态切换时的微小动画效果"""
    from PyQt5.QtCore import QPropertyAnimation, QEasingCurve
    
    # 可选：轻微弹跳效果
    # 这里简化实现，实际可以用 QPropertyAnimation
    pass
# >>> TASK-A: 动画过渡 END <<<
```

## 🧪 测试检查清单

- [ ] 程序能正常启动
- [ ] 窗口阴影显示正常
- [ ] 鼠标悬停时有视觉反馈
- [ ] 气泡样式更美观
- [ ] 动画播放流畅
- [ ] 没有性能问题（CPU占用正常）
- [ ] 不影响拖拽功能
- [ ] 不影响手势识别

## ⚠️ 注意事项

1. **只改视觉相关代码** — 不要碰功能逻辑
2. **用注释标记区域** — `>>> TASK-A: xxx START <<<` 和 `>>> TASK-A: xxx END <<<`
3. **保持向后兼容** — 新效果应该是可选的，不影响核心功能
4. **性能考虑** — 阴影效果可能影响性能，如果卡顿就降低模糊半径
5. **动画资源** — 如果要替换GIF，确保尺寸和帧率兼容

## 📝 提交规范

```
[Task-A] 简短描述

示例：
[Task-A] 添加窗口阴影效果
[Task-A] 优化气泡渐变样式
[Task-A] 添加鼠标悬停反馈
```

---

*任务版本: v1.0*
*创建时间: 2026-06-17*
*终端: 终端A（质感升级专用）*
