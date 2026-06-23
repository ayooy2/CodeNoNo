"""
皮肤商店对话框
显示皮肤列表、预览、购买、装备
"""

from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QListWidget, QListWidgetItem,
                             QGroupBox, QMessageBox, QFrame)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QPixmap, QColor


class SkinShopDialog(QDialog):
    """皮肤商店对话框"""

    # 信号
    skin_purchased = pyqtSignal(str)
    skin_equipped = pyqtSignal(str)

    def __init__(self, skin_shop, parent=None):
        super().__init__(parent)

        self.skin_shop = skin_shop

        self.setWindowTitle("🛒 皮肤商店")
        self.setMinimumSize(500, 600)
        self.setWindowFlags(Qt.Dialog | Qt.WindowStaysOnTopHint)

        self.init_ui()
        self.refresh_shop()

    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # 标题和金币
        header_layout = QHBoxLayout()

        title_label = QLabel("🛒 皮肤商店")
        title_label.setStyleSheet("""
            QLabel {
                font-size: 20px;
                font-weight: bold;
                color: #40caff;
            }
        """)
        header_layout.addWidget(title_label)

        header_layout.addStretch()

        self.coins_label = QLabel(f"💰 {self.skin_shop.get_coins()}")
        self.coins_label.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: bold;
                color: #ffd700;
            }
        """)
        header_layout.addWidget(self.coins_label)

        layout.addLayout(header_layout)

        # 分隔线
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("background-color: rgba(64, 202, 255, 0.3);")
        layout.addWidget(line)

        # 主内容区域
        content_layout = QHBoxLayout()

        # 左侧：皮肤列表
        list_group = QGroupBox("皮肤列表")
        list_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: bold;
                color: #ecf6ff;
                border: 1px solid rgba(64, 202, 255, 0.3);
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        list_layout = QVBoxLayout(list_group)

        self.skin_list = QListWidget()
        self.skin_list.setStyleSheet("""
            QListWidget {
                background-color: #1e1e1e;
                color: #ecf6ff;
                border: 1px solid rgba(64, 202, 255, 0.3);
                border-radius: 5px;
                padding: 5px;
            }
            QListWidget::item {
                padding: 8px;
                border-bottom: 1px solid #333;
            }
            QListWidget::item:selected {
                background-color: rgba(64, 202, 255, 0.2);
            }
            QListWidget::item:hover {
                background-color: rgba(64, 202, 255, 0.1);
            }
        """)
        self.skin_list.currentItemChanged.connect(self.on_skin_selected)
        list_layout.addWidget(self.skin_list)

        content_layout.addWidget(list_group)

        # 右侧：皮肤详情
        detail_group = QGroupBox("皮肤详情")
        detail_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: bold;
                color: #ecf6ff;
                border: 1px solid rgba(64, 202, 255, 0.3);
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        detail_layout = QVBoxLayout(detail_group)

        # 预览图
        self.preview_label = QLabel()
        self.preview_label.setFixedSize(150, 150)
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setStyleSheet("""
            QLabel {
                border: 2px solid rgba(64, 202, 255, 0.3);
                border-radius: 10px;
                background-color: #2d2d2d;
            }
        """)
        detail_layout.addWidget(self.preview_label, alignment=Qt.AlignCenter)

        # 皮肤名称
        self.name_label = QLabel("选择一个皮肤")
        self.name_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #40caff;")
        self.name_label.setAlignment(Qt.AlignCenter)
        detail_layout.addWidget(self.name_label)

        # 皮肤描述
        self.desc_label = QLabel("")
        self.desc_label.setStyleSheet("font-size: 14px; color: #d4d4d4;")
        self.desc_label.setAlignment(Qt.AlignCenter)
        self.desc_label.setWordWrap(True)
        detail_layout.addWidget(self.desc_label)

        # 稀有度
        self.rarity_label = QLabel("")
        self.rarity_label.setStyleSheet("font-size: 14px;")
        self.rarity_label.setAlignment(Qt.AlignCenter)
        detail_layout.addWidget(self.rarity_label)

        # 价格/状态
        self.price_label = QLabel("")
        self.price_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        self.price_label.setAlignment(Qt.AlignCenter)
        detail_layout.addWidget(self.price_label)

        # 按钮
        self.buy_btn = QPushButton("购买")
        self.buy_btn.setStyleSheet("""
            QPushButton {
                background-color: #40caff;
                color: white;
                border: none;
                border-radius: 15px;
                padding: 10px 30px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #35b8e8;
            }
            QPushButton:disabled {
                background-color: #666;
            }
        """)
        self.buy_btn.clicked.connect(self.purchase_skin)
        self.buy_btn.setEnabled(False)
        detail_layout.addWidget(self.buy_btn)

        self.equip_btn = QPushButton("装备")
        self.equip_btn.setStyleSheet("""
            QPushButton {
                background-color: #4ec9b0;
                color: white;
                border: none;
                border-radius: 15px;
                padding: 10px 30px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a89a;
            }
            QPushButton:disabled {
                background-color: #666;
            }
        """)
        self.equip_btn.clicked.connect(self.equip_skin)
        self.equip_btn.setEnabled(False)
        detail_layout.addWidget(self.equip_btn)

        detail_layout.addStretch()

        content_layout.addWidget(detail_group)

        layout.addLayout(content_layout)

        # 底部按钮
        bottom_layout = QHBoxLayout()

        refresh_btn = QPushButton("刷新")
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #333;
                color: #d4d4d4;
                border: 1px solid #555;
                border-radius: 5px;
                padding: 8px 15px;
            }
            QPushButton:hover {
                background-color: #444;
            }
        """)
        refresh_btn.clicked.connect(self.refresh_shop)
        bottom_layout.addWidget(refresh_btn)

        bottom_layout.addStretch()

        close_btn = QPushButton("关闭")
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44747;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 20px;
            }
            QPushButton:hover {
                background-color: #d43d3d;
            }
        """)
        close_btn.clicked.connect(self.close)
        bottom_layout.addWidget(close_btn)

        layout.addLayout(bottom_layout)

    def refresh_shop(self):
        """刷新商店"""
        self.skin_list.clear()

        for skin_id, skin_info in self.skin_shop.get_all_skins().items():
            # 状态图标
            if skin_info["locked"]:
                status = "🔒"
            else:
                status = "✓"

            # 稀有度颜色
            rarity_color = self.skin_shop.get_rarity_color(skin_info["rarity"])

            item = QListWidgetItem(f"{status} {skin_info['name']}")
            item.setData(0, skin_id)
            item.setForeground(QColor(rarity_color))
            self.skin_list.addItem(item)

        # 更新金币显示
        self.coins_label.setText(f"💰 {self.skin_shop.get_coins()}")

    def on_skin_selected(self, current, previous):
        """皮肤选择变化"""
        if not current:
            return

        skin_id = current.data(0)
        skin_info = self.skin_shop.get_skin(skin_id)

        if not skin_info:
            return

        # 更新详情
        self.name_label.setText(skin_info.name)
        self.desc_label.setText(skin_info.description)

        # 稀有度
        rarity_color = self.skin_shop.get_rarity_color(skin_info.rarity)
        rarity_names = {
            "common": "普通",
            "uncommon": "非凡",
            "rare": "稀有",
            "epic": "史诗",
            "legendary": "传说",
        }
        rarity_name = rarity_names.get(skin_info.rarity, "普通")
        self.rarity_label.setText(f"稀有度: {rarity_name}")
        self.rarity_label.setStyleSheet(f"font-size: 14px; color: {rarity_color};")

        # 预览图
        if skin_info.preview:
            self.preview_label.setPixmap(
                skin_info.preview.scaled(150, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            )
        else:
            self.preview_label.setText("无预览")

        # 价格/状态
        if skin_info.locked:
            self.price_label.setText(f"价格: {skin_info.price} 💰")
            self.price_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #ffd700;")
            self.buy_btn.setEnabled(self.skin_shop.get_coins() >= skin_info.price)
            self.equip_btn.setEnabled(False)
        else:
            self.price_label.setText("已拥有")
            self.price_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #4ec9b0;")
            self.buy_btn.setEnabled(False)
            self.equip_btn.setEnabled(True)

    def purchase_skin(self):
        """购买皮肤"""
        item = self.skin_list.currentItem()
        if not item:
            return

        skin_id = item.data(0)
        skin_info = self.skin_shop.get_skin(skin_id)

        if not skin_info:
            return

        # 确认购买
        reply = QMessageBox.question(
            self, "确认购买",
            f"确定要花费 {skin_info.price} 💰 购买 {skin_info.name} 吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            if self.skin_shop.purchase_skin(skin_id):
                QMessageBox.information(self, "购买成功", f"成功购买 {skin_info.name}！")
                self.skin_purchased.emit(skin_id)
                self.refresh_shop()
                self.on_skin_selected(item, None)
            else:
                QMessageBox.warning(self, "购买失败", "金币不足！")

    def equip_skin(self):
        """装备皮肤"""
        item = self.skin_list.currentItem()
        if not item:
            return

        skin_id = item.data(0)

        if self.skin_shop.equip_skin(skin_id):
            QMessageBox.information(self, "装备成功", "皮肤已装备！")
            self.skin_equipped.emit(skin_id)
            self.refresh_shop()


# 测试代码
if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication
    from skin_shop import SkinShop

    app = QApplication(sys.argv)

    # 创建皮肤商店
    shop = SkinShop()
    shop.add_coins(1000)  # 添加测试金币

    # 创建商店对话框
    dialog = SkinShopDialog(shop)
    dialog.show()

    sys.exit(app.exec())
