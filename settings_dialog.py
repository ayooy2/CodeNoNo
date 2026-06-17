"""
设置对话框模块
提供设置界面供用户调整桌宠配置
"""

from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QSlider, QCheckBox,
                             QComboBox, QTabWidget, QWidget, QGroupBox,
                             QLineEdit, QMessageBox, QListWidget,
                             QListWidgetItem, QFrame)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QPixmap, QIcon


class SettingsDialog(QDialog):
    """设置对话框"""

    # 信号
    settings_changed = pyqtSignal(dict)
    skin_changed = pyqtSignal(str)

    def __init__(self, config, skin_manager=None, sound_manager=None, parent=None):
        super().__init__(parent)
        self.config = config.copy()
        self.skin_manager = skin_manager
        self.sound_manager = sound_manager

        self.setWindowTitle("超能NoNo桌宠 - 设置")
        self.setMinimumWidth(450)
        self.setMinimumHeight(500)

        self.init_ui()

    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)

        # 标签页
        tabs = QTabWidget()

        # 基本设置标签页
        basic_tab = self.create_basic_tab()
        tabs.addTab(basic_tab, "基本设置")

        # 外观设置标签页
        appearance_tab = self.create_appearance_tab()
        tabs.addTab(appearance_tab, "外观设置")

        # 声音设置标签页
        sound_tab = self.create_sound_tab()
        tabs.addTab(sound_tab, "声音设置")

        # 数据管理标签页
        data_tab = self.create_data_tab()
        tabs.addTab(data_tab, "数据管理")

        layout.addWidget(tabs)

        # 按钮
        button_layout = QHBoxLayout()

        save_btn = QPushButton("保存")
        save_btn.clicked.connect(self.save_settings)
        button_layout.addWidget(save_btn)

        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)

        reset_btn = QPushButton("恢复默认")
        reset_btn.clicked.connect(self.reset_settings)
        button_layout.addWidget(reset_btn)

        layout.addLayout(button_layout)

    def create_basic_tab(self):
        """创建基本设置标签页"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # 宠物名称
        name_group = QGroupBox("宠物名称")
        name_layout = QVBoxLayout()

        self.name_input = QLineEdit(self.config.get("pet_name", "超能NoNo"))
        name_layout.addWidget(QLabel("给你的宠物起个名字："))
        name_layout.addWidget(self.name_input)
        name_group.setLayout(name_layout)
        layout.addWidget(name_group)

        # 启动设置
        startup_group = QGroupBox("启动设置")
        startup_layout = QVBoxLayout()

        self.auto_start_cb = QCheckBox("开机自动启动")
        self.auto_start_cb.setChecked(self.config.get("auto_start", False))
        startup_layout.addWidget(self.auto_start_cb)

        self.minimize_cb = QCheckBox("启动时最小化到系统托盘")
        self.minimize_cb.setChecked(self.config.get("minimize_to_tray", False))
        startup_layout.addWidget(self.minimize_cb)

        startup_group.setLayout(startup_layout)
        layout.addWidget(startup_group)

        # 交互设置
        interaction_group = QGroupBox("交互设置")
        interaction_layout = QVBoxLayout()

        self.drag_enabled_cb = QCheckBox("允许拖拽移动")
        self.drag_enabled_cb.setChecked(self.config.get("drag_enabled", True))
        interaction_layout.addWidget(self.drag_enabled_cb)

        self.auto_move_cb = QCheckBox("允许随机移动")
        self.auto_move_cb.setChecked(self.config.get("auto_move", True))
        interaction_layout.addWidget(self.auto_move_cb)

        interaction_group.setLayout(interaction_layout)
        layout.addWidget(interaction_group)

        layout.addStretch()
        return tab

    def create_appearance_tab(self):
        """创建外观设置标签页"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # 皮肤选择
        skin_group = QGroupBox("皮肤选择")
        skin_layout = QVBoxLayout()

        if self.skin_manager:
            self.skin_list = QListWidget()
            self.skin_list.setMinimumHeight(200)

            # 添加默认皮肤
            default_item = QListWidgetItem("默认皮肤")
            default_item.setData(Qt.UserRole, "default")
            self.skin_list.addItem(default_item)

            # 添加其他皮肤
            for skin_info in self.skin_manager.get_skin_list():
                item = QListWidgetItem(skin_info["name"])
                item.setData(Qt.UserRole, skin_info["id"])
                self.skin_list.addItem(item)

            self.skin_list.currentItemChanged.connect(self.on_skin_selected)
            skin_layout.addWidget(self.skin_list)

            # 皮肤预览
            self.skin_preview = QLabel()
            self.skin_preview.setFixedSize(200, 200)
            self.skin_preview.setAlignment(Qt.AlignCenter)
            self.skin_preview.setStyleSheet("border: 1px solid #ccc;")
            self.skin_preview.setText("选择皮肤查看预览")
            skin_layout.addWidget(self.skin_preview)

            # 皮肤管理按钮
            skin_btn_layout = QHBoxLayout()

            import_btn = QPushButton("导入皮肤")
            import_btn.clicked.connect(self.import_skin)
            skin_btn_layout.addWidget(import_btn)

            export_btn = QPushButton("导出皮肤")
            export_btn.clicked.connect(self.export_skin)
            skin_btn_layout.addWidget(export_btn)

            create_btn = QPushButton("创建模板")
            create_btn.clicked.connect(self.create_skin_template)
            skin_btn_layout.addWidget(create_btn)

            skin_layout.addLayout(skin_btn_layout)
        else:
            skin_layout.addWidget(QLabel("皮肤管理器未启用"))

        skin_group.setLayout(skin_layout)
        layout.addWidget(skin_group)

        # 窗口设置
        window_group = QGroupBox("窗口设置")
        window_layout = QVBoxLayout()

        opacity_layout = QHBoxLayout()
        opacity_layout.addWidget(QLabel("窗口透明度："))
        self.opacity_slider = QSlider(Qt.Horizontal)
        self.opacity_slider.setRange(50, 100)
        self.opacity_slider.setValue(self.config.get("opacity", 100))
        opacity_layout.addWidget(self.opacity_slider)
        self.opacity_label = QLabel(f"{self.config.get('opacity', 100)}%")
        opacity_layout.addWidget(self.opacity_label)
        self.opacity_slider.valueChanged.connect(
            lambda v: self.opacity_label.setText(f"{v}%")
        )
        window_layout.addLayout(opacity_layout)

        window_group.setLayout(window_layout)
        layout.addWidget(window_group)

        layout.addStretch()
        return tab

    def create_sound_tab(self):
        """创建声音设置标签页"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # 声音开关
        sound_group = QGroupBox("声音设置")
        sound_layout = QVBoxLayout()

        self.sound_enabled_cb = QCheckBox("启用音效")
        self.sound_enabled_cb.setChecked(
            self.sound_manager.enabled if self.sound_manager else False
        )
        sound_layout.addWidget(self.sound_enabled_cb)

        # 音量控制
        volume_layout = QHBoxLayout()
        volume_layout.addWidget(QLabel("音量："))
        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(
            int(self.sound_manager.volume * 100) if self.sound_manager else 50
        )
        volume_layout.addWidget(self.volume_slider)
        self.volume_label = QLabel(f"{self.volume_slider.value()}%")
        volume_layout.addWidget(self.volume_label)
        self.volume_slider.valueChanged.connect(
            lambda v: self.volume_label.setText(f"{v}%")
        )
        sound_layout.addLayout(volume_layout)

        # 测试按钮
        test_btn = QPushButton("测试音效")
        test_btn.clicked.connect(self.test_sound)
        sound_layout.addWidget(test_btn)

        sound_group.setLayout(sound_layout)
        layout.addWidget(sound_group)

        # 可用音效列表
        if self.sound_manager:
            available_group = QGroupBox("可用音效")
            available_layout = QVBoxLayout()

            available_sounds = self.sound_manager.get_available_sounds()
            if available_sounds:
                for sound in available_sounds:
                    available_layout.addWidget(QLabel(f"• {sound}"))
            else:
                available_layout.addWidget(QLabel("未找到音效文件"))
                available_layout.addWidget(QLabel("请将WAV音效文件放入 assets/sounds/ 目录"))

            available_group.setLayout(available_layout)
            layout.addWidget(available_group)

        layout.addStretch()
        return tab

    def create_data_tab(self):
        """创建数据管理标签页"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # 记忆数据
        memory_group = QGroupBox("记忆数据")
        memory_layout = QVBoxLayout()

        memory_layout.addWidget(QLabel("记忆数据保存了你和宠物的互动历史"))

        memory_btn_layout = QHBoxLayout()

        view_memory_btn = QPushButton("查看记忆")
        view_memory_btn.clicked.connect(self.view_memory)
        memory_btn_layout.addWidget(view_memory_btn)

        clear_memory_btn = QPushButton("清除记忆")
        clear_memory_btn.clicked.connect(self.clear_memory)
        memory_btn_layout.addWidget(clear_memory_btn)

        memory_layout.addLayout(memory_btn_layout)
        memory_group.setLayout(memory_layout)
        layout.addWidget(memory_group)

        # 配置数据
        config_group = QGroupBox("配置数据")
        config_layout = QVBoxLayout()

        config_layout.addWidget(QLabel("配置数据保存了程序的设置"))

        config_btn_layout = QHBoxLayout()

        export_config_btn = QPushButton("导出配置")
        export_config_btn.clicked.connect(self.export_config)
        config_btn_layout.addWidget(export_config_btn)

        import_config_btn = QPushButton("导入配置")
        import_config_btn.clicked.connect(self.import_config)
        config_btn_layout.addWidget(import_config_btn)

        config_layout.addLayout(config_btn_layout)
        config_group.setLayout(config_layout)
        layout.addWidget(config_group)

        # 版本信息
        version_group = QGroupBox("版本信息")
        version_layout = QVBoxLayout()
        version_layout.addWidget(QLabel("超能NoNo桌宠 v2.0"))
        version_layout.addWidget(QLabel("使用 PyQt5 开发"))
        version_group.setLayout(version_layout)
        layout.addWidget(version_group)

        layout.addStretch()
        return tab

    def on_skin_selected(self, current, previous):
        """皮肤选择改变"""
        if current:
            skin_id = current.data(Qt.UserRole)
            if skin_id == "default":
                self.skin_preview.setText("默认皮肤")
            elif self.skin_manager:
                skin = self.skin_manager.get_skin(skin_id)
                if skin and skin.preview:
                    self.skin_preview.setPixmap(
                        skin.preview.scaled(200, 200, Qt.KeepAspectRatio)
                    )
                else:
                    self.skin_preview.setText(skin.name if skin else "无预览")

    def import_skin(self):
        """导入皮肤"""
        from PyQt5.QtWidgets import QFileDialog
        folder = QFileDialog.getExistingDirectory(self, "选择皮肤文件夹")
        if folder and self.skin_manager:
            if self.skin_manager.import_skin(folder):
                QMessageBox.information(self, "成功", "皮肤导入成功！")
                self.refresh_skin_list()
            else:
                QMessageBox.warning(self, "失败", "皮肤导入失败！")

    def export_skin(self):
        """导出皮肤"""
        if not self.skin_list.currentItem():
            QMessageBox.warning(self, "提示", "请先选择要导出的皮肤")
            return

        skin_id = self.skin_list.currentItem().data(Qt.UserRole)
        if skin_id == "default":
            QMessageBox.warning(self, "提示", "默认皮肤无法导出")
            return

        from PyQt5.QtWidgets import QFileDialog
        folder = QFileDialog.getExistingDirectory(self, "选择导出位置")
        if folder and self.skin_manager:
            if self.skin_manager.export_skin(skin_id, folder):
                QMessageBox.information(self, "成功", "皮肤导出成功！")
            else:
                QMessageBox.warning(self, "失败", "皮肤导出失败！")

    def create_skin_template(self):
        """创建皮肤模板"""
        from PyQt5.QtWidgets import QInputDialog
        name, ok = QInputDialog.getText(self, "创建皮肤模板", "输入皮肤名称：")
        if ok and name and self.skin_manager:
            path = self.skin_manager.create_skin_template(name)
            QMessageBox.information(
                self, "成功",
                f"皮肤模板已创建：\n{path}"
            )
            self.refresh_skin_list()

    def refresh_skin_list(self):
        """刷新皮肤列表"""
        if hasattr(self, 'skin_list') and self.skin_manager:
            self.skin_list.clear()

            default_item = QListWidgetItem("默认皮肤")
            default_item.setData(Qt.UserRole, "default")
            self.skin_list.addItem(default_item)

            for skin_info in self.skin_manager.get_skin_list():
                item = QListWidgetItem(skin_info["name"])
                item.setData(Qt.UserRole, skin_info["id"])
                self.skin_list.addItem(item)

    def test_sound(self):
        """测试音效"""
        if self.sound_manager:
            self.sound_manager.play("click")

    def view_memory(self):
        """查看记忆"""
        from pathlib import Path
        import json

        memory_path = Path(__file__).parent / "data" / "memory.json"
        if memory_path.exists():
            try:
                with open(memory_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    stats = data.get("stats", {})
                    memories = data.get("memories", [])

                    summary = f"""
记忆摘要：
=========
在一起天数：{(stats.get('days_together', 0) if stats.get('first_meet') else 0)}
点击次数：{stats.get('total_clicks', 0)}
喂食次数：{stats.get('total_feeds', 0)}
玩耍次数：{stats.get('total_plays', 0)}

最近互动：
"""
                    for mem in memories[-5:]:
                        summary += f"\n{mem['time']} - {mem['type']}"

                    QMessageBox.information(self, "记忆", summary)
            except Exception as e:
                QMessageBox.warning(self, "错误", f"读取记忆失败：{e}")
        else:
            QMessageBox.information(self, "记忆", "还没有记忆数据")

    def clear_memory(self):
        """清除记忆"""
        reply = QMessageBox.question(
            self, "确认",
            "确定要清除所有记忆吗？\n此操作不可恢复！",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            from pathlib import Path
            memory_path = Path(__file__).parent / "data" / "memory.json"
            if memory_path.exists():
                memory_path.unlink()
            QMessageBox.information(self, "成功", "记忆已清除")

    def export_config(self):
        """导出配置"""
        import json
        from PyQt5.QtWidgets import QFileDialog

        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出配置", "config.json", "JSON文件 (*.json)"
        )

        if file_path:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
            QMessageBox.information(self, "成功", "配置已导出")

    def import_config(self):
        """导入配置"""
        import json
        from PyQt5.QtWidgets import QFileDialog

        file_path, _ = QFileDialog.getOpenFileName(
            self, "导入配置", "", "JSON文件 (*.json)"
        )

        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
                self.load_settings_to_ui()
                QMessageBox.information(self, "成功", "配置已导入")
            except Exception as e:
                QMessageBox.warning(self, "错误", f"导入失败：{e}")

    def load_settings_to_ui(self):
        """加载设置到界面"""
        self.name_input.setText(self.config.get("pet_name", "超能NoNo"))
        self.auto_start_cb.setChecked(self.config.get("auto_start", False))
        self.minimize_cb.setChecked(self.config.get("minimize_to_tray", False))
        self.drag_enabled_cb.setChecked(self.config.get("drag_enabled", True))
        self.auto_move_cb.setChecked(self.config.get("auto_move", True))
        self.opacity_slider.setValue(self.config.get("opacity", 100))

    def save_settings(self):
        """保存设置"""
        self.config["pet_name"] = self.name_input.text()
        self.config["auto_start"] = self.auto_start_cb.isChecked()
        self.config["minimize_to_tray"] = self.minimize_cb.isChecked()
        self.config["drag_enabled"] = self.drag_enabled_cb.isChecked()
        self.config["auto_move"] = self.auto_move_cb.isChecked()
        self.config["opacity"] = self.opacity_slider.value()

        # 保存音效设置
        if self.sound_manager:
            self.sound_manager.set_enabled(self.sound_enabled_cb.isChecked())
            self.sound_manager.set_volume(self.volume_slider.value() / 100)

        # 保存皮肤设置
        if self.skin_manager and hasattr(self, 'skin_list'):
            current_item = self.skin_list.currentItem()
            if current_item:
                skin_id = current_item.data(Qt.UserRole)
                if skin_id != "default":
                    self.skin_changed.emit(skin_id)

        self.settings_changed.emit(self.config)
        self.accept()

    def reset_settings(self):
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
                "auto_start": False,
                "minimize_to_tray": False,
                "drag_enabled": True,
                "auto_move": True,
                "opacity": 100
            }
            self.load_settings_to_ui()
