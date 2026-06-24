"""
皮肤商店模块
管理皮肤的预览、购买、切换
"""

import json
from pathlib import Path
from PyQt5.QtCore import QObject, pyqtSignal
from PyQt5.QtGui import QPixmap


class SkinItem:
    """皮肤商品"""

    def __init__(self, skin_id, name, description, price, preview_path=None,
                 category="normal", rarity="common", locked=True):
        self.id = skin_id
        self.name = name
        self.description = description
        self.price = price
        self.preview_path = preview_path
        self.category = category
        self.rarity = rarity
        self.locked = locked

        # 预览图
        self.preview = None
        self._load_preview()

    def _load_preview(self):
        """加载预览图"""
        if self.preview_path and Path(self.preview_path).exists():
            self.preview = QPixmap(self.preview_path)

    def to_dict(self):
        """转换为字典"""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "price": self.price,
            "preview_path": self.preview_path,
            "category": self.category,
            "rarity": self.rarity,
            "locked": self.locked,
        }

    @classmethod
    def from_dict(cls, data):
        """从字典创建"""
        return cls(
            skin_id=data["id"],
            name=data["name"],
            description=data.get("description", ""),
            price=data.get("price", 0),
            preview_path=data.get("preview_path"),
            category=data.get("category", "normal"),
            rarity=data.get("rarity", "common"),
            locked=data.get("locked", True),
        )


class SkinShop(QObject):
    """皮肤商店"""

    # 信号
    skin_purchased = pyqtSignal(str)    # 皮肤购买信号
    skin_equipped = pyqtSignal(str)     # 皮肤装备信号
    coins_changed = pyqtSignal(int)     # 金币变化信号

    # 皮肤稀有度
    RARITY_COLORS = {
        "common": "#aaaaaa",      # 普通 - 灰色
        "uncommon": "#1eff00",    # 非凡 - 绿色
        "rare": "#0070ff",        # 稀有 - 蓝色
        "epic": "#a335ee",        # 史诗 - 紫色
        "legendary": "#ff8000",   # 传说 - 橙色
    }

    # 默认皮肤定义
    DEFAULT_SKINS = {
        "default": {
            "name": "默认皮肤",
            "description": "超能NoNo的默认皮肤",
            "price": 0,
            "category": "basic",
            "rarity": "common",
            "locked": False,
        },
        "cute": {
            "name": "可爱猫",
            "description": "更加可爱的猫咪造型",
            "price": 100,
            "category": "cute",
            "rarity": "uncommon",
            "locked": True,
        },
        "cool": {
            "name": "酷猫",
            "description": "酷酷的猫咪造型",
            "price": 200,
            "category": "cool",
            "rarity": "rare",
            "locked": True,
        },
        "royal": {
            "name": "皇家猫",
            "description": "高贵的皇家猫咪",
            "price": 500,
            "category": "royal",
            "rarity": "epic",
            "locked": True,
        },
        "super": {
            "name": "超能猫",
            "description": "传说中的超能猫咪",
            "price": 1000,
            "category": "super",
            "rarity": "legendary",
            "locked": True,
        },
        "ninja": {
            "name": "忍者猫",
            "description": "神秘的忍者猫咪",
            "price": 300,
            "category": "special",
            "rarity": "rare",
            "locked": True,
        },
        "wizard": {
            "name": "法师猫",
            "description": "会魔法的猫咪",
            "price": 400,
            "category": "special",
            "rarity": "epic",
            "locked": True,
        },
        "pirate": {
            "name": "海盗猫",
            "description": "航海的猫咪船长",
            "price": 350,
            "category": "special",
            "rarity": "rare",
            "locked": True,
        },
    }

    def __init__(self, data_path=None, parent=None):
        super().__init__(parent)

        # 数据路径
        if data_path:
            self.data_path = Path(data_path)
        else:
            self.data_path = Path(__file__).parent / "data" / "skin_shop.json"

        # 皮肤字典
        self.skins = {}

        # 金币
        self.coins = 0

        # 当前装备的皮肤
        self.equipped_skin = "default"

        # 加载数据
        self._load_data()

    def _load_data(self):
        """加载数据"""
        # 先添加默认皮肤
        for skin_id, config in self.DEFAULT_SKINS.items():
            if skin_id not in self.skins:
                skin_path = Path(__file__).parent / "assets" / "skins" / skin_id
                preview_path = skin_path / "preview.png" if skin_path.exists() else None
                self.skins[skin_id] = SkinItem(
                    skin_id=skin_id,
                    preview_path=str(preview_path) if preview_path else None,
                    **config
                )

        # 然后从文件加载保存的状态
        if self.data_path.exists():
            try:
                with open(self.data_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                # 加载皮肤状态
                if "skins" in data:
                    for skin_id, skin_data in data["skins"].items():
                        if skin_id in self.skins:
                            self.skins[skin_id].locked = skin_data.get("locked", True)

                # 加载金币
                self.coins = data.get("coins", 0)

                # 加载装备的皮肤
                self.equipped_skin = data.get("equipped_skin", "default")

            except Exception as e:
                print(f"[SkinShop] 加载数据失败: {e}")

    def _save_data(self):
        """保存数据"""
        try:
            self.data_path.parent.mkdir(parents=True, exist_ok=True)
            data = {
                "coins": self.coins,
                "equipped_skin": self.equipped_skin,
                "skins": {sid: {"locked": s.locked} for sid, s in self.skins.items()},
                "timestamp": __import__("time").strftime("%Y-%m-%d %H:%M:%S"),
            }
            with open(self.data_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[SkinShop] 保存数据失败: {e}")

    def get_coins(self):
        """获取金币数量"""
        return self.coins

    def add_coins(self, amount):
        """添加金币"""
        self.coins += amount
        self.coins_changed.emit(self.coins)
        self._save_data()

    def spend_coins(self, amount):
        """花费金币"""
        if self.coins >= amount:
            self.coins -= amount
            self.coins_changed.emit(self.coins)
            self._save_data()
            return True
        return False

    def get_skin(self, skin_id):
        """获取皮肤"""
        return self.skins.get(skin_id)

    def get_all_skins(self):
        """获取所有皮肤"""
        return {sid: s.to_dict() for sid, s in self.skins.items()}

    def get_unlocked_skins(self):
        """获取已解锁的皮肤"""
        return {sid: s.to_dict() for sid, s in self.skins.items() if not s.locked}

    def get_locked_skins(self):
        """获取未解锁的皮肤"""
        return {sid: s.to_dict() for sid, s in self.skins.items() if s.locked}

    def get_skins_by_category(self, category):
        """按分类获取皮肤"""
        return {sid: s.to_dict() for sid, s in self.skins.items()
                if s.category == category}

    def get_skins_by_rarity(self, rarity):
        """按稀有度获取皮肤"""
        return {sid: s.to_dict() for sid, s in self.skins.items()
                if s.rarity == rarity}

    def purchase_skin(self, skin_id):
        """购买皮肤"""
        if skin_id not in self.skins:
            return False

        skin = self.skins[skin_id]

        # 检查是否已解锁
        if not skin.locked:
            return False

        # 检查金币是否足够
        if self.coins < skin.price:
            return False

        # 花费金币
        self.coins -= skin.price
        skin.locked = False

        # 保存数据
        self._save_data()

        # 发送信号
        self.skin_purchased.emit(skin_id)
        self.coins_changed.emit(self.coins)

        return True

    def equip_skin(self, skin_id):
        """装备皮肤"""
        if skin_id not in self.skins:
            return False

        skin = self.skins[skin_id]

        # 检查是否已解锁
        if skin.locked:
            return False

        # 装备皮肤
        self.equipped_skin = skin_id

        # 保存数据
        self._save_data()

        # 发送信号
        self.skin_equipped.emit(skin_id)

        return True

    def get_equipped_skin(self):
        """获取当前装备的皮肤"""
        return self.equipped_skin

    def get_equipped_skin_info(self):
        """获取当前装备皮肤的信息"""
        if self.equipped_skin in self.skins:
            return self.skins[self.equipped_skin].to_dict()
        return None

    def is_skin_owned(self, skin_id):
        """检查是否拥有皮肤"""
        if skin_id in self.skins:
            return not self.skins[skin_id].locked
        return False

    def get_skin_price(self, skin_id):
        """获取皮肤价格"""
        if skin_id in self.skins:
            return self.skins[skin_id].price
        return -1

    def get_rarity_color(self, rarity):
        """获取稀有度颜色"""
        return self.RARITY_COLORS.get(rarity, "#ffffff")

    def get_shop_status(self):
        """获取商店状态"""
        total_skins = len(self.skins)
        unlocked_skins = sum(1 for s in self.skins.values() if not s.locked)

        return {
            "coins": self.coins,
            "total_skins": total_skins,
            "unlocked_skins": unlocked_skins,
            "locked_skins": total_skins - unlocked_skins,
            "equipped_skin": self.equipped_skin,
        }

    def add_custom_skin(self, skin_id, name, description, price,
                       preview_path=None, category="custom", rarity="common"):
        """添加自定义皮肤"""
        if skin_id in self.skins:
            return False

        self.skins[skin_id] = SkinItem(
            skin_id=skin_id,
            name=name,
            description=description,
            price=price,
            preview_path=preview_path,
            category=category,
            rarity=rarity,
            locked=True,
        )

        self._save_data()
        return True


# 测试代码
if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QWidget,
                                 QLabel, QPushButton, QListWidget, QListWidgetItem)

    app = QApplication(sys.argv)

    # 创建主窗口
    window = QMainWindow()
    window.setWindowTitle("皮肤商店测试")
    window.setGeometry(100, 100, 500, 600)

    # 创建中心部件
    central = QWidget()
    layout = QVBoxLayout(central)

    # 创建皮肤商店
    shop = SkinShop()

    # 状态显示
    status_label = QLabel(f"金币: {shop.get_coins()}")
    status_label.setStyleSheet("font-size: 16px; font-weight: bold;")
    layout.addWidget(status_label)

    # 皮肤列表
    skin_list = QListWidget()
    layout.addWidget(skin_list)

    def refresh_list():
        skin_list.clear()
        for skin_id, skin in shop.get_all_skins().items():
            status = "✓ 已拥有" if not skin["locked"] else f"🔒 {skin['price']}金币"
            item = QListWidgetItem(f"{skin['name']} - {status}")
            item.setData(0, skin_id)
            skin_list.addItem(item)

    refresh_list()

    # 购买按钮
    def purchase_selected():
        item = skin_list.currentItem()
        if item:
            skin_id = item.data(0)
            if shop.purchase_skin(skin_id):
                status_label.setText(f"金币: {shop.get_coins()}")
                refresh_list()
            else:
                status_label.setText("金币不足或已拥有")

    purchase_btn = QPushButton("购买选中皮肤")
    purchase_btn.clicked.connect(purchase_selected)
    layout.addWidget(purchase_btn)

    # 添加金币按钮
    def add_coins():
        shop.add_coins(100)
        status_label.setText(f"金币: {shop.get_coins()}")

    add_coins_btn = QPushButton("添加100金币")
    add_coins_btn.clicked.connect(add_coins)
    layout.addWidget(add_coins_btn)

    # 连接信号
    shop.skin_purchased.connect(lambda sid: print(f"购买皮肤: {sid}"))
    shop.skin_equipped.connect(lambda sid: print(f"装备皮肤: {sid}"))

    window.setCentralWidget(central)
    window.show()

    sys.exit(app.exec())
