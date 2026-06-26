"""
设置对话框模块
提供设置界面供用户调整桌宠配置
包含三个标签页：提醒管理、通用设置、关于
"""

import json
from pathlib import Path
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QSlider, QCheckBox,
                             QComboBox, QTabWidget, QWidget, QGroupBox,
                             QLineEdit, QMessageBox, QListWidget,
                             QListWidgetItem, QFrame, QSpinBox,
                             QFormLayout, QScrollArea, QGridLayout)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QPixmap, QIcon


# ==================== 样式常量 ====================

DIALOG_STYLE = """
QDialog {
    background-color: #1e1e2e;
    color: #cdd6f4;
}
QTabWidget::pane {
    border: 1px solid #45475a;
    border-radius: 6px;
    background-color: #1e1e2e;
}
QTabBar::tab {
    background-color: #313244;
    color: #a6adc8;
    padding: 8px 20px;
    margin-right: 2px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    font-size: 13px;
}
QTabBar::tab:selected {
    background-color: #1e1e2e;
    color: #89b4fa;
    border-bottom: 2px solid #89b4fa;
}
QTabBar::tab:hover {
    background-color: #45475a;
}
QGroupBox {
    font-size: 13px;
    font-weight: 600;
    color: #89b4fa;
    border: 1px solid #45475a;
    border-radius: 8px;
    margin-top: 12px;
    padding-top: 16px;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
}
QLabel {
    color: #cdd6f4;
    font-size: 12px;
}
QPushButton {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 6px;
    padding: 6px 16px;
    font-size: 12px;
}
QPushButton:hover {
    background-color: #45475a;
    border-color: #89b4fa;
}
QPushButton:pressed {
    background-color: #585b70;
}
QPushButton#primary_btn {
    background-color: #89b4fa;
    color: #1e1e2e;
    font-weight: 600;
}
QPushButton#primary_btn:hover {
    background-color: #b4d0fb;
}
QPushButton#danger_btn {
    background-color: #f38ba8;
    color: #1e1e2e;
}
QPushButton#danger_btn:hover {
    background-color: #f5a0b8;
}
QLineEdit, QSpinBox {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 12px;
}
QLineEdit:focus, QSpinBox:focus {
    border-color: #89b4fa;
}
QComboBox {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 12px;
}
QComboBox::drop-down {
    border: none;
    width: 20px;
}
QComboBox QAbstractItemView {
    background-color: #313244;
    color: #cdd6f4;
    selection-background-color: #45475a;
}
QCheckBox {
    color: #cdd6f4;
    font-size: 12px;
    spacing: 8px;
}
QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border-radius: 4px;
    border: 1px solid #45475a;
    background-color: #313244;
}
QCheckBox::indicator:checked {
    background-color: #89b4fa;
    border-color: #89b4fa;
}
QSlider::groove:horizontal {
    height: 6px;
    background-color: #45475a;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    width: 16px;
    height: 16px;
    margin: -5px 0;
    background-color: #89b4fa;
    border-radius: 8px;
}
QSlider::sub-page:horizontal {
    background-color: #89b4fa;
    border-radius: 3px;
}
QListWidget {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 6px;
    font-size: 12px;
}
QListWidget::item {
    padding: 8px;
    border-bottom: 1px solid #45475a;
}
QListWidget::item:selected {
    background-color: #45475a;
}
QListWidget::item:hover {
    background-color: #3b3d50;
}
"""


class ReminderEditDialog(QDialog):
    """提醒编辑对话框（添加/编辑）"""

    def __init__(self, parent=None, reminder_data=None):
        super().__init__(parent)
        self.reminder_data = reminder_data
        self.setWindowTitle("编辑提醒" if reminder_data else "添加提醒")
        self.setMinimumWidth(360)
        self.setStyleSheet(DIALOG_STYLE)
        self.init_ui()

    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        # 表单
        form = QFormLayout()
        form.setSpacing(10)

        # 名称
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("例如：喝水提醒")
        if self.reminder_data:
            self.name_input.setText(self.reminder_data.get("name", ""))
        form.addRow("名称：", self.name_input)

        # 消息内容
        self.message_input = QLineEdit()
        self.message_input.setPlaceholderText("例如：记得喝水哦！")
        if self.reminder_data:
            self.message_input.setText(self.reminder_data.get("message", ""))
        form.addRow("消息：", self.message_input)

        # 图标
        self.icon_input = QLineEdit()
        self.icon_input.setPlaceholderText("例如：💧")
        self.icon_input.setMaximumWidth(80)
        if self.reminder_data:
            self.icon_input.setText(self.reminder_data.get("icon", "⏰"))
        else:
            self.icon_input.setText("⏰")
        form.addRow("图标：", self.icon_input)

        # 间隔时间
        self.interval_spin = QSpinBox()
        self.interval_spin.setRange(5, 1440)
        self.interval_spin.setSuffix(" 分钟")
        self.interval_spin.setSingleStep(5)
        if self.reminder_data:
            self.interval_spin.setValue(self.reminder_data.get("interval_minutes", 30))
        else:
            self.interval_spin.setValue(30)
        form.addRow("间隔：", self.interval_spin)

        # 启用开关
        self.enabled_cb = QCheckBox("启用此提醒")
        if self.reminder_data:
            self.enabled_cb.setChecked(self.reminder_data.get("enabled", True))
        else:
            self.enabled_cb.setChecked(True)
        form.addRow("", self.enabled_cb)

        # 声音开关
        self.sound_cb = QCheckBox("触发时播放音效")
        if self.reminder_data:
            self.sound_cb.setChecked(self.reminder_data.get("sound", True))
        else:
            self.sound_cb.setChecked(True)
        form.addRow("", self.sound_cb)

        layout.addLayout(form)

        # 分隔线
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("background-color: #45475a;")
        layout.addWidget(line)

        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        save_btn = QPushButton("保存")
        save_btn.setObjectName("primary_btn")
        save_btn.clicked.connect(self._on_save)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

    def _on_save(self):
        """保存"""
        name = self.name_input.text().strip()
        message = self.message_input.text().strip()

        if not name:
            QMessageBox.warning(self, "提示", "请输入提醒名称")
            return
        if not message:
            QMessageBox.warning(self, "提示", "请输入提醒消息")
            return

        self.accept()

    def get_data(self):
        """获取编辑后的数据"""
        return {
            "name": self.name_input.text().strip(),
            "message": self.message_input.text().strip(),
            "icon": self.icon_input.text().strip() or "⏰",
            "interval_minutes": self.interval_spin.value(),
            "enabled": self.enabled_cb.isChecked(),
            "sound": self.sound_cb.isChecked(),
        }


class SettingsDialog(QDialog):
    """设置对话框"""

    # 信号
    settings_changed = pyqtSignal(dict)
    skin_changed = pyqtSignal(str)

    def __init__(self, config, skin_manager=None, sound_manager=None,
                 reminder_system=None, parent=None):
        super().__init__(parent)
        self.config = config.copy()
        self.skin_manager = skin_manager
        self.sound_manager = sound_manager
        self.reminder_system = reminder_system

        # 设置文件路径
        self.settings_path = Path(__file__).parent / "data" / "settings.json"

        # 加载已保存的设置
        self._load_settings()

        self.setWindowTitle("超能NoNo桌宠 - 设置")
        self.setMinimumWidth(500)
        self.setMinimumHeight(520)
        self.setStyleSheet(DIALOG_STYLE)

        self.init_ui()

    def _load_settings(self):
        """从 data/settings.json 加载设置"""
        if self.settings_path.exists():
            try:
                with open(self.settings_path, 'r', encoding='utf-8') as f:
                    saved = json.load(f)
                    # 合并到 config（保存的设置优先）
                    for key, value in saved.items():
                        if key not in self.config or key in (
                            "animation_speed", "bubble_duration",
                            "auto_start", "minimize_to_tray"
                        ):
                            self.config[key] = value
            except Exception as e:
                print(f"[Settings] 加载设置失败: {e}")

    def _save_settings_file(self):
        """保存设置到 data/settings.json"""
        try:
            self.settings_path.parent.mkdir(parents=True, exist_ok=True)
            # 只保存用户可控的设置项
            save_data = {
                "pet_name": self.config.get("pet_name", "超能NoNo"),
                "animation_speed": self.config.get("animation_speed", "medium"),
                "bubble_duration": self.config.get("bubble_duration", 3),
                "auto_start": self.config.get("auto_start", False),
                "minimize_to_tray": self.config.get("minimize_to_tray", False),
                "opacity": self.config.get("opacity", 100),
                "sound_enabled": self.config.get("sound_enabled", True),
                "sound_volume": self.config.get("sound_volume", 0.5),
            }
            with open(self.settings_path, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[Settings] 保存设置失败: {e}")

    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        # 标签页
        tabs = QTabWidget()

        # 提醒标签页
        reminder_tab = self._create_reminder_tab()
        tabs.addTab(reminder_tab, "⏰ 提醒")

        # 通用标签页
        general_tab = self._create_general_tab()
        tabs.addTab(general_tab, "⚙️ 通用")

        # 关于标签页
        about_tab = self._create_about_tab()
        tabs.addTab(about_tab, "ℹ️ 关于")

        layout.addWidget(tabs)

        # 底部按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        reset_btn = QPushButton("恢复默认")
        reset_btn.clicked.connect(self._reset_settings)
        btn_layout.addWidget(reset_btn)

        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        save_btn = QPushButton("保存")
        save_btn.setObjectName("primary_btn")
        save_btn.clicked.connect(self._save_settings)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

    # ==================== 提醒标签页 ====================

    def _create_reminder_tab(self):
        """创建提醒管理标签页"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(10)

        # 说明
        desc = QLabel("管理定时提醒，帮助你保持健康的工作习惯")
        desc.setStyleSheet("color: #a6adc8; font-size: 12px;")
        layout.addWidget(desc)

        # 提醒列表
        self.reminder_list = QListWidget()
        self.reminder_list.setMinimumHeight(260)
        self._refresh_reminder_list()
        layout.addWidget(self.reminder_list)

        # 操作按钮
        btn_layout = QHBoxLayout()

        add_btn = QPushButton("➕ 添加提醒")
        add_btn.setObjectName("primary_btn")
        add_btn.clicked.connect(self._add_reminder)
        btn_layout.addWidget(add_btn)

        edit_btn = QPushButton("✏️ 编辑")
        edit_btn.clicked.connect(self._edit_reminder)
        btn_layout.addWidget(edit_btn)

        delete_btn = QPushButton("🗑️ 删除")
        delete_btn.setObjectName("danger_btn")
        delete_btn.clicked.connect(self._delete_reminder)
        btn_layout.addWidget(delete_btn)

        btn_layout.addStretch()

        # 启用/禁用开关
        self.reminder_toggle = QCheckBox("全部启用")
        self.reminder_toggle.setChecked(True)
        self.reminder_toggle.stateChanged.connect(self._toggle_all_reminders)
        btn_layout.addWidget(self.reminder_toggle)

        layout.addLayout(btn_layout)

        return tab

    def _refresh_reminder_list(self):
        """刷新提醒列表"""
        self.reminder_list.clear()
        if not self.reminder_system:
            self.reminder_list.addItem("提醒系统未启用")
            return

        reminders = self.reminder_system.get_all_reminders()
        if not reminders:
            self.reminder_list.addItem("暂无提醒")
            return

        for rid, data in reminders.items():
            status = "✅" if data.get("enabled", True) else "❌"
            icon = data.get("icon", "⏰")
            name = data.get("name", "未命名")
            interval = data.get("interval_minutes", 30)
            count = data.get("trigger_count", 0)

            # 格式化间隔时间
            if interval >= 60:
                time_str = f"{interval // 60}小时{interval % 60}分钟" if interval % 60 else f"{interval // 60}小时"
            else:
                time_str = f"{interval}分钟"

            text = f"{status} {icon} {name}  |  每{time_str}  |  已触发{count}次"
            item = QListWidgetItem(text)
            item.setData(Qt.UserRole, rid)
            self.reminder_list.addItem(item)

    def _add_reminder(self):
        """添加提醒"""
        if not self.reminder_system:
            QMessageBox.warning(self, "提示", "提醒系统未启用")
            return

        dlg = ReminderEditDialog(parent=self)
        if dlg.exec_() == QDialog.Accepted:
            data = dlg.get_data()
            # 生成唯一 ID
            rid = f"custom_{data['name'].replace(' ', '_')}_{len(self.reminder_system.reminders)}"
            success = self.reminder_system.add_reminder(
                reminder_id=rid,
                name=data["name"],
                message=data["message"],
                icon=data["icon"],
                interval_minutes=data["interval_minutes"],
                enabled=data["enabled"],
                sound=data["sound"],
            )
            if success:
                self._refresh_reminder_list()
            else:
                QMessageBox.warning(self, "提示", "添加失败，可能已存在同名提醒")

    def _edit_reminder(self):
        """编辑提醒"""
        if not self.reminder_system:
            return

        current = self.reminder_list.currentItem()
        if not current:
            QMessageBox.information(self, "提示", "请先选择要编辑的提醒")
            return

        rid = current.data(Qt.UserRole)
        if not rid:
            return

        reminder = self.reminder_system.get_reminder(rid)
        if not reminder:
            return

        reminder_data = reminder.to_dict()
        dlg = ReminderEditDialog(parent=self, reminder_data=reminder_data)
        if dlg.exec_() == QDialog.Accepted:
            data = dlg.get_data()
            self.reminder_system.update_reminder(rid, **data)
            self._refresh_reminder_list()

    def _delete_reminder(self):
        """删除提醒"""
        if not self.reminder_system:
            return

        current = self.reminder_list.currentItem()
        if not current:
            QMessageBox.information(self, "提示", "请先选择要删除的提醒")
            return

        rid = current.data(Qt.UserRole)
        if not rid:
            return

        reminder = self.reminder_system.get_reminder(rid)
        name = reminder.name if reminder else rid

        reply = QMessageBox.question(
            self, "确认删除",
            f"确定要删除提醒「{name}」吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.reminder_system.remove_reminder(rid)
            self._refresh_reminder_list()

    def _toggle_all_reminders(self, state):
        """全部启用/禁用"""
        if not self.reminder_system:
            return

        enabled = state == Qt.Checked
        for rid in self.reminder_system.reminders:
            if enabled:
                self.reminder_system.enable_reminder(rid)
            else:
                self.reminder_system.disable_reminder(rid)
        self._refresh_reminder_list()

    # ==================== 通用标签页 ====================

    def _create_general_tab(self):
        """创建通用设置标签页"""
        tab = QWidget()
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("QScrollArea { background: transparent; }")

        content = QWidget()
        content.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(content)
        layout.setSpacing(14)

        # --- 外观设置 ---
        appearance_group = QGroupBox("外观设置")
        appearance_layout = QVBoxLayout()

        # 窗口透明度
        opacity_row = QHBoxLayout()
        opacity_row.addWidget(QLabel("透明度："))
        self.opacity_slider = QSlider(Qt.Horizontal)
        self.opacity_slider.setRange(50, 100)
        self.opacity_slider.setValue(self.config.get("opacity", 100))
        opacity_row.addWidget(self.opacity_slider)
        self.opacity_label = QLabel(f"{self.config.get('opacity', 100)}%")
        self.opacity_label.setMinimumWidth(40)
        opacity_row.addWidget(self.opacity_label)
        self.opacity_slider.valueChanged.connect(
            lambda v: self.opacity_label.setText(f"{v}%")
        )
        appearance_layout.addLayout(opacity_row)

        appearance_group.setLayout(appearance_layout)
        layout.addWidget(appearance_group)

        # --- 动画设置 ---
        animation_group = QGroupBox("动画设置")
        animation_layout = QVBoxLayout()

        # 动画速度
        speed_row = QHBoxLayout()
        speed_row.addWidget(QLabel("动画速度："))
        self.speed_combo = QComboBox()
        self.speed_combo.addItem("慢", "slow")
        self.speed_combo.addItem("中", "medium")
        self.speed_combo.addItem("快", "fast")
        # 设置当前值
        current_speed = self.config.get("animation_speed", "medium")
        speed_map = {"slow": 0, "medium": 1, "fast": 2}
        self.speed_combo.setCurrentIndex(speed_map.get(current_speed, 1))
        speed_row.addWidget(self.speed_combo)
        speed_row.addStretch()
        animation_layout.addLayout(speed_row)

        # 速度说明
        speed_desc = QLabel("慢 = 60fps  |  中 = 100fps  |  快 = 150fps")
        speed_desc.setStyleSheet("color: #6c7086; font-size: 11px; margin-left: 60px;")
        animation_layout.addWidget(speed_desc)

        animation_group.setLayout(animation_layout)
        layout.addWidget(animation_group)

        # --- 气泡设置 ---
        bubble_group = QGroupBox("气泡设置")
        bubble_layout = QVBoxLayout()

        # 气泡显示时长
        duration_row = QHBoxLayout()
        duration_row.addWidget(QLabel("显示时长："))
        self.duration_slider = QSlider(Qt.Horizontal)
        self.duration_slider.setRange(2, 10)
        self.duration_slider.setValue(self.config.get("bubble_duration", 3))
        duration_row.addWidget(self.duration_slider)
        self.duration_label = QLabel(f"{self.config.get('bubble_duration', 3)}秒")
        self.duration_label.setMinimumWidth(40)
        duration_row.addWidget(self.duration_label)
        self.duration_slider.valueChanged.connect(
            lambda v: self.duration_label.setText(f"{v}秒")
        )
        bubble_layout.addLayout(duration_row)

        bubble_group.setLayout(bubble_layout)
        layout.addWidget(bubble_group)

        # --- 启动设置 ---
        startup_group = QGroupBox("启动设置")
        startup_layout = QVBoxLayout()

        self.auto_start_cb = QCheckBox("开机自动启动（仅UI，暂不生效）")
        self.auto_start_cb.setChecked(self.config.get("auto_start", False))
        startup_layout.addWidget(self.auto_start_cb)

        self.minimize_cb = QCheckBox("启动时最小化到系统托盘")
        self.minimize_cb.setChecked(self.config.get("minimize_to_tray", False))
        startup_layout.addWidget(self.minimize_cb)

        startup_group.setLayout(startup_layout)
        layout.addWidget(startup_group)

        # --- 音效设置 ---
        sound_group = QGroupBox("音效设置")
        sound_layout = QVBoxLayout()

        self.sound_enabled_cb = QCheckBox("启用音效")
        self.sound_enabled_cb.setChecked(
            self.sound_manager.enabled if self.sound_manager
            else self.config.get("sound_enabled", True)
        )
        sound_layout.addWidget(self.sound_enabled_cb)

        volume_row = QHBoxLayout()
        volume_row.addWidget(QLabel("音量："))
        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setRange(0, 100)
        vol = int(self.sound_manager.volume * 100) if self.sound_manager else int(self.config.get("sound_volume", 0.5) * 100)
        self.volume_slider.setValue(vol)
        volume_row.addWidget(self.volume_slider)
        self.volume_label = QLabel(f"{vol}%")
        self.volume_label.setMinimumWidth(40)
        volume_row.addWidget(self.volume_label)
        self.volume_slider.valueChanged.connect(
            lambda v: self.volume_label.setText(f"{v}%")
        )
        sound_layout.addLayout(volume_row)

        # 测试按钮
        test_btn = QPushButton("🔊 测试音效")
        test_btn.clicked.connect(self._test_sound)
        sound_layout.addWidget(test_btn)

        sound_group.setLayout(sound_layout)
        layout.addWidget(sound_group)

        layout.addStretch()

        scroll.setWidget(content)

        tab_layout = QVBoxLayout(tab)
        tab_layout.setContentsMargins(0, 0, 0, 0)
        tab_layout.addWidget(scroll)
        return tab

    # ==================== 关于标签页 ====================

    def _create_about_tab(self):
        """创建关于标签页"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(16)

        # 顶部间距
        layout.addSpacing(20)

        # 应用名称
        title = QLabel("超能NoNo桌宠")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 22px; font-weight: 700; color: #89b4fa;")
        layout.addWidget(title)

        # 版本号
        version = QLabel("v2.1")
        version.setAlignment(Qt.AlignCenter)
        version.setStyleSheet("font-size: 14px; color: #a6adc8;")
        layout.addWidget(version)

        layout.addSpacing(10)

        # 描述卡片
        desc_group = QGroupBox("项目简介")
        desc_layout = QVBoxLayout()
        desc_text = QLabel(
            "基于 PyQt5 开发的桌面宠物应用，拥有丰富的交互功能：\n\n"
            "• 多种动画状态（闲置、行走、开心、悲伤等）\n"
            "• AI 智能对话\n"
            "• 手势识别召唤\n"
            "• 情绪与成长系统\n"
            "• 定时健康提醒\n"
            "• 成就系统\n"
            "• 节日彩蛋\n"
            "• 随机事件"
        )
        desc_text.setWordWrap(True)
        desc_text.setStyleSheet("color: #cdd6f4; line-height: 1.8;")
        desc_layout.addWidget(desc_text)
        desc_group.setLayout(desc_layout)
        layout.addWidget(desc_group)

        # 技术栈
        tech_group = QGroupBox("技术栈")
        tech_layout = QVBoxLayout()
        tech_text = QLabel(
            "Python 3.10 + PyQt5 + OpenCV + Pillow"
        )
        tech_text.setStyleSheet("color: #a6adc8;")
        tech_layout.addWidget(tech_text)
        tech_group.setLayout(tech_layout)
        layout.addWidget(tech_group)

        # 致谢
        thanks_group = QGroupBox("致谢")
        thanks_layout = QVBoxLayout()
        thanks_text = QLabel(
            "原始项目：Dqd02/CodeX_Pet_NoNo\n"
            "图标素材来源：CodeX_Pet_NoNo 项目资源"
        )
        thanks_text.setStyleSheet("color: #a6adc8;")
        thanks_layout.addWidget(thanks_text)
        thanks_group.setLayout(thanks_layout)
        layout.addWidget(thanks_group)

        layout.addStretch()

        return tab

    # ==================== 操作方法 ====================

    def _test_sound(self):
        """测试音效"""
        if self.sound_manager:
            self.sound_manager.play("click")

    def _save_settings(self):
        """保存设置"""
        # 收集界面值
        self.config["opacity"] = self.opacity_slider.value()
        self.config["animation_speed"] = self.speed_combo.currentData()
        self.config["bubble_duration"] = self.duration_slider.value()
        self.config["auto_start"] = self.auto_start_cb.isChecked()
        self.config["minimize_to_tray"] = self.minimize_cb.isChecked()
        self.config["sound_enabled"] = self.sound_enabled_cb.isChecked()
        self.config["sound_volume"] = self.volume_slider.value() / 100

        # 应用音效设置
        if self.sound_manager:
            self.sound_manager.set_enabled(self.config["sound_enabled"])
            self.sound_manager.set_volume(self.config["sound_volume"])

        # 保存到文件
        self._save_settings_file()

        # 发送信号
        self.settings_changed.emit(self.config)
        self.accept()

    def _reset_settings(self):
        """恢复默认设置"""
        reply = QMessageBox.question(
            self, "确认",
            "确定要恢复默认设置吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.config = {
                "pet_name": "超能NoNo",
                "animation_speed": "medium",
                "bubble_duration": 3,
                "auto_start": False,
                "minimize_to_tray": False,
                "opacity": 100,
                "sound_enabled": True,
                "sound_volume": 0.5,
            }
            # 刷新界面
            self.opacity_slider.setValue(100)
            self.speed_combo.setCurrentIndex(1)
            self.duration_slider.setValue(3)
            self.auto_start_cb.setChecked(False)
            self.minimize_cb.setChecked(False)
            self.sound_enabled_cb.setChecked(True)
            self.volume_slider.setValue(50)

    def load_settings_to_ui(self):
        """加载设置到界面（兼容旧接口）"""
        if hasattr(self, 'opacity_slider'):
            self.opacity_slider.setValue(self.config.get("opacity", 100))
        if hasattr(self, 'speed_combo'):
            speed_map = {"slow": 0, "medium": 1, "fast": 2}
            self.speed_combo.setCurrentIndex(
                speed_map.get(self.config.get("animation_speed", "medium"), 1)
            )
        if hasattr(self, 'duration_slider'):
            self.duration_slider.setValue(self.config.get("bubble_duration", 3))
        if hasattr(self, 'auto_start_cb'):
            self.auto_start_cb.setChecked(self.config.get("auto_start", False))
        if hasattr(self, 'minimize_cb'):
            self.minimize_cb.setChecked(self.config.get("minimize_to_tray", False))
