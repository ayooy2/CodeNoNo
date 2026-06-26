"""
状态面板模块
显示桌宠的情绪状态、成长等级、成就、在线时长等信息
圆角、阴影、渐变背景的美观面板
"""

import time
import json
from pathlib import Path
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QProgressBar, QFrame, QGraphicsDropShadowEffect,
                             QScrollArea, QWidget)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QColor, QLinearGradient, QPainter, QBrush


class StatusPanel(QDialog):
    """状态面板 - 美观的弹出式面板"""

    panel_closed = pyqtSignal()

    def __init__(self, emotion_system=None, growth_system=None,
                 skin_shop=None, achievement_system=None,
                 config=None, state_ref=None, parent=None):
        super().__init__(parent)

        self.emotion = emotion_system
        self.growth = growth_system
        self.skin_shop = skin_shop
        self.achievement_system = achievement_system
        self.config = config or {}
        self.state_ref = state_ref  # 主窗口 current_state 引用回调

        # 在线时长起点
        self._start_time = time.time()

        self.setWindowTitle("NoNo 状态面板")
        self.setFixedSize(340, 620)
        self.setWindowFlags(Qt.Dialog | Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)

        self._build_ui()

        # 自动刷新定时器：每5秒更新
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._refresh)
        self._timer.start(5000)

        # 初始刷新
        self._refresh()

    # ==================== 界面构建 ====================

    def _build_ui(self):
        """构建界面"""
        # 外层容器（带透明背景 + 圆角阴影）
        self._bg = QFrame(self)
        self._bg.setGeometry(10, 10, 320, 600)
        self._bg.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1a1a2e, stop:0.5 #16213e, stop:1 #0f3460);
                border: 1px solid rgba(64, 202, 255, 0.25);
                border-radius: 16px;
            }
        """)

        # 阴影
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(24)
        shadow.setOffset(0, 4)
        shadow.setColor(QColor(0, 0, 0, 160))
        self._bg.setGraphicsEffect(shadow)

        # 主布局
        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)

        # 内部容器
        content = QFrame()
        content.setStyleSheet("QFrame { background: transparent; border: none; }")
        layout = QVBoxLayout(content)
        layout.setSpacing(8)
        layout.setContentsMargins(16, 16, 16, 12)

        # ---- 标题栏 ----
        layout.addWidget(self._make_title())

        # ---- 基本信息 ----
        layout.addWidget(self._make_section_line())
        layout.addWidget(self._make_basic_section())

        # ---- 四维属性 ----
        layout.addWidget(self._make_section_line())
        layout.addWidget(self._make_attr_section())

        # ---- 当前状态 ----
        layout.addWidget(self._make_state_section())

        # ---- 成就区域 ----
        layout.addWidget(self._make_section_line())
        layout.addWidget(self._make_achievement_section())

        # ---- 在线时长 ----
        layout.addWidget(self._make_section_line())
        layout.addWidget(self._make_online_section())

        # ---- 关闭提示 ----
        tip = QLabel("点击任意位置关闭")
        tip.setAlignment(Qt.AlignCenter)
        tip.setStyleSheet("color: rgba(255,255,255,0.3); font-size: 11px; padding-top: 4px;")
        layout.addWidget(tip)

        layout.addStretch()
        root.addWidget(content)

    # ---------- 组件工厂 ----------

    def _make_title(self):
        """标题"""
        lbl = QLabel("NoNo 状态面板")
        lbl.setAlignment(Qt.AlignCenter)
        lbl.setStyleSheet("""
            font-size: 18px; font-weight: bold; color: #40caff;
            padding: 4px 0;
            letter-spacing: 2px;
        """)
        return lbl

    def _make_section_line(self):
        """分隔线"""
        line = QFrame()
        line.setFixedHeight(1)
        line.setStyleSheet("background: rgba(64,202,255,0.15);")
        return line

    # ---- 基本信息 ----

    def _make_basic_section(self):
        frame = QFrame()
        frame.setStyleSheet("QFrame { background: transparent; border: none; }")
        layout = QVBoxLayout(frame)
        layout.setSpacing(4)
        layout.setContentsMargins(0, 4, 0, 4)

        self._lbl_name = QLabel()
        self._lbl_name.setStyleSheet("font-size: 16px; font-weight: bold; color: #e2e8f0;")
        layout.addWidget(self._lbl_name)

        self._lbl_level = QLabel()
        self._lbl_level.setStyleSheet("font-size: 14px; color: #40caff; font-weight: bold;")
        layout.addWidget(self._lbl_level)

        self._lbl_stage = QLabel()
        self._lbl_stage.setStyleSheet("font-size: 12px; color: #dcdcaa;")
        layout.addWidget(self._lbl_stage)

        # 经验条
        exp_row = QHBoxLayout()
        exp_lbl = QLabel("EXP")
        exp_lbl.setFixedWidth(32)
        exp_lbl.setStyleSheet("color: #569cd6; font-size: 12px; font-weight: bold;")
        exp_row.addWidget(exp_lbl)

        self._exp_bar = QProgressBar()
        self._exp_bar.setRange(0, 100)
        self._exp_bar.setTextVisible(False)
        self._exp_bar.setFixedHeight(10)
        self._exp_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid rgba(86,156,214,0.3);
                border-radius: 5px; background: #1a1a2e;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #569cd6, stop:1 #40caff);
                border-radius: 5px;
            }
        """)
        exp_row.addWidget(self._exp_bar)

        self._lbl_exp = QLabel()
        self._lbl_exp.setFixedWidth(70)
        self._lbl_exp.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self._lbl_exp.setStyleSheet("color: #569cd6; font-size: 11px;")
        exp_row.addWidget(self._lbl_exp)

        layout.addLayout(exp_row)
        return frame

    # ---- 四维属性 ----

    def _make_attr_section(self):
        frame = QFrame()
        frame.setStyleSheet("QFrame { background: transparent; border: none; }")
        layout = QVBoxLayout(frame)
        layout.setSpacing(5)
        layout.setContentsMargins(0, 4, 0, 4)

        header = QLabel("四维属性")
        header.setStyleSheet("font-size: 13px; font-weight: bold; color: #ecf6ff; padding-bottom: 2px;")
        layout.addWidget(header)

        self._attr_bars = {}
        attr_items = [
            ("happiness", "心情", "❤️", "#FF6B9D"),
            ("energy",     "体力", "⚡",     "#4ec9b0"),
            ("hunger",     "饥饿", "🍖", "#dcdcaa"),
            ("affection",  "亲密", "💖", "#c586c0"),
        ]

        for key, name, icon, color in attr_items:
            row = QHBoxLayout()

            # 图标 + 名称
            icon_lbl = QLabel(f"{icon} {name}")
            icon_lbl.setFixedWidth(70)
            icon_lbl.setStyleSheet(f"color: {color}; font-size: 12px;")
            row.addWidget(icon_lbl)

            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setTextVisible(False)
            bar.setFixedHeight(10)
            bar.setStyleSheet(f"""
                QProgressBar {{
                    border: 1px solid rgba(255,255,255,0.08);
                    border-radius: 5px; background: #1a1a2e;
                }}
                QProgressBar::chunk {{
                    background: {color};
                    border-radius: 5px;
                }}
            """)
            row.addWidget(bar)

            val_lbl = QLabel("0")
            val_lbl.setFixedWidth(30)
            val_lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            val_lbl.setStyleSheet(f"color: {color}; font-size: 12px; font-weight: bold;")
            row.addWidget(val_lbl)

            layout.addLayout(row)
            self._attr_bars[key] = {"bar": bar, "val": val_lbl}

        return frame

    # ---- 当前状态 ----

    def _make_state_section(self):
        frame = QFrame()
        frame.setStyleSheet("QFrame { background: transparent; border: none; }")
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(0, 2, 0, 2)

        lbl = QLabel("当前动作:")
        lbl.setStyleSheet("color: #8899aa; font-size: 12px;")
        layout.addWidget(lbl)

        self._lbl_state = QLabel("--")
        self._lbl_state.setStyleSheet("color: #e2e8f0; font-size: 12px; font-weight: bold;")
        layout.addWidget(self._lbl_state)

        layout.addStretch()
        return frame

    # ---- 成就 ----

    def _make_achievement_section(self):
        frame = QFrame()
        frame.setStyleSheet("QFrame { background: transparent; border: none; }")
        layout = QVBoxLayout(frame)
        layout.setSpacing(4)
        layout.setContentsMargins(0, 4, 0, 4)

        self._lbl_ach_header = QLabel("成就")
        self._lbl_ach_header.setStyleSheet("font-size: 13px; font-weight: bold; color: #ecf6ff;")
        layout.addWidget(self._lbl_ach_header)

        # 最近 3 个成就标签
        self._ach_labels = []
        for _ in range(3):
            lbl = QLabel()
            lbl.setStyleSheet("color: #8899aa; font-size: 11px; padding-left: 8px;")
            lbl.setWordWrap(True)
            lbl.hide()
            layout.addWidget(lbl)
            self._ach_labels.append(lbl)

        # 无成就提示
        self._lbl_no_ach = QLabel("暂无已解锁成就，继续努力吧！")
        self._lbl_no_ach.setStyleSheet("color: rgba(255,255,255,0.25); font-size: 11px; font-style: italic; padding-left: 8px;")
        layout.addWidget(self._lbl_no_ach)

        return frame

    # ---- 在线时长 ----

    def _make_online_section(self):
        frame = QFrame()
        frame.setStyleSheet("QFrame { background: transparent; border: none; }")
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(0, 2, 0, 2)

        lbl = QLabel("在线时长:")
        lbl.setStyleSheet("color: #8899aa; font-size: 12px;")
        layout.addWidget(lbl)

        self._lbl_online = QLabel("0 分钟")
        self._lbl_online.setStyleSheet("color: #40caff; font-size: 12px; font-weight: bold;")
        layout.addWidget(self._lbl_online)

        layout.addStretch()
        return frame

    # ==================== 数据刷新 ====================

    def _refresh(self):
        """每 5 秒刷新一次面板数据"""
        self._update_basic()
        self._update_attrs()
        self._update_state()
        self._update_achievements()
        self._update_online()

    def _update_basic(self):
        """刷新基本信息"""
        pet_name = self.config.get("pet_name", "NoNo")
        self._lbl_name.setText(pet_name)

        if self.growth:
            level = self.growth.get_level()
            stage = self.growth.get_stage_name()
            exp = self.growth.get_exp()
            to_next = self.growth.get_exp_to_next_level()
            progress = self.growth.get_exp_progress()

            self._lbl_level.setText(f"Lv.{level}")
            self._lbl_stage.setText(f"阶段: {stage}")
            self._exp_bar.setValue(int(progress))
            self._lbl_exp.setText(f"{exp} / {exp + to_next}")

    def _update_attrs(self):
        """刷新四维属性"""
        if not self.emotion:
            return
        values = self.emotion.get_all_values()
        for key, widgets in self._attr_bars.items():
            val = values.get(key, 0)
            widgets["bar"].setValue(int(val))
            widgets["val"].setText(f"{val:.0f}")

    def _update_state(self):
        """刷新当前动画状态"""
        state_map = {
            "idle": "发呆", "walk": "散步", "walk-left": "向左走",
            "walk-right": "向右走", "running-left": "奔跑(左)",
            "running-right": "奔跑(右)", "angry": "生气",
            "waving": "打招呼", "play": "玩耍", "sad": "伤心",
            "think": "思考", "happy": "开心", "eat": "吃东西",
            "sleep": "睡觉", "waiting": "等待", "jumping": "蹦跳",
            "review": "审查", "failed": "沮丧",
        }
        current = "idle"
        if self.state_ref:
            try:
                current = self.state_ref()
            except Exception:
                pass
        self._lbl_state.setText(state_map.get(current, current))

    def _update_achievements(self):
        """刷新成就信息"""
        if not self.achievement_system:
            return

        progress = self.achievement_system.get_progress()
        total = progress.get("total", 0)
        unlocked = progress.get("unlocked", 0)
        self._lbl_ach_header.setText(f"成就  {unlocked}/{total}")

        # 获取已解锁成就，按解锁时间倒序取最近 3 个
        unlocked_achs = self.achievement_system.get_unlocked_achievements()
        if not unlocked_achs or not isinstance(unlocked_achs, dict):
            self._lbl_no_ach.show()
            for lbl in self._ach_labels:
                lbl.hide()
            return
        recent = sorted(unlocked_achs.values(),
                        key=lambda a: a.get("unlock_time") or "",
                        reverse=True)[:3]

        if recent:
            self._lbl_no_ach.hide()
            for i, ach in enumerate(recent):
                icon = ach.get("icon", "")
                name = ach.get("name", "")
                desc = ach.get("description", "")
                self._ach_labels[i].setText(f"{icon} {name} - {desc}")
                self._ach_labels[i].show()
            # 隐藏多余标签
            for j in range(len(recent), 3):
                self._ach_labels[j].hide()
        else:
            self._lbl_no_ach.show()
            for lbl in self._ach_labels:
                lbl.hide()

    def _update_online(self):
        """刷新在线时长"""
        elapsed = int(time.time() - self._start_time)
        if elapsed < 60:
            text = f"{elapsed} 秒"
        elif elapsed < 3600:
            text = f"{elapsed // 60} 分钟"
        else:
            h = elapsed // 3600
            m = (elapsed % 3600) // 60
            text = f"{h} 小时 {m} 分钟"
        self._lbl_online.setText(text)

    # ==================== 交互 ====================

    def mousePressEvent(self, event):
        """点击任意位置关闭面板"""
        self.close()

    def paintEvent(self, event):
        """绘制半透明背景遮罩"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(QColor(0, 0, 0, 80))
        painter.setPen(Qt.NoPen)
        painter.drawRect(self.rect())

    def closeEvent(self, event):
        """关闭事件"""
        self._timer.stop()
        self.panel_closed.emit()
        super().closeEvent(event)

    def showEvent(self, event):
        """显示时重启定时器"""
        super().showEvent(event)
        self._timer.start(5000)
        self._refresh()


# 测试代码
if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication
    from emotion_system import EmotionState
    from growth_system import GrowthSystem

    app = QApplication(sys.argv)
    emotion = EmotionState()
    growth = GrowthSystem()

    panel = StatusPanel(
        emotion_system=emotion,
        growth_system=growth,
        config={"pet_name": "超能NoNo"},
    )
    panel.show()
    sys.exit(app.exec())
