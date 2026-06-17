"""
皮肤管理模块
处理桌宠皮肤的切换和管理
"""

import json
from pathlib import Path
from PyQt5.QtGui import QPixmap, QIcon


class Skin:
    """皮肤数据类"""

    def __init__(self, name, path, description=""):
        self.name = name
        self.path = Path(path)
        self.description = description
        self.preview = None
        self.animations = {}

        # 加载预览图
        self.load_preview()

    def load_preview(self):
        """加载皮肤预览图"""
        preview_path = self.path / "preview.png"
        if preview_path.exists():
            self.preview = QPixmap(str(preview_path))

    def load_animations(self):
        """加载皮肤动画"""
        animation_types = [
            "idle", "walk", "sleep", "play",
            "eat", "happy", "sad", "angry",
            "think", "wave"
        ]

        for anim_type in animation_types:
            gif_path = self.path / f"{anim_type}.gif"
            if gif_path.exists():
                self.animations[anim_type] = str(gif_path)

        return self.animations

    def has_animation(self, anim_type):
        """检查是否有指定动画"""
        return anim_type in self.animations

    def get_animation_path(self, anim_type):
        """获取动画路径"""
        return self.animations.get(anim_type)


class SkinManager:
    """皮肤管理器"""

    def __init__(self, assets_path):
        self.assets_path = Path(assets_path)
        self.skins_path = self.assets_path / "skins"
        self.skins = {}
        self.current_skin = None

        # 扫描皮肤
        self.scan_skins()

    def scan_skins(self):
        """扫描可用皮肤"""
        if not self.skins_path.exists():
            self.skins_path.mkdir(parents=True, exist_ok=True)
            return

        # 扫描每个子目录作为皮肤
        for skin_dir in self.skins_path.iterdir():
            if skin_dir.is_dir():
                # 检查是否有必要的文件
                has_idle = (skin_dir / "idle.gif").exists()
                has_preview = (skin_dir / "preview.png").exists()

                if has_idle:
                    # 读取皮肤信息
                    info_path = skin_dir / "info.json"
                    name = skin_dir.name
                    description = ""

                    if info_path.exists():
                        try:
                            with open(info_path, 'r', encoding='utf-8') as f:
                                info = json.load(f)
                                name = info.get("name", name)
                                description = info.get("description", "")
                        except:
                            pass

                    # 创建皮肤对象
                    skin = Skin(name, skin_dir, description)
                    self.skins[skin_dir.name] = skin

    def get_skin_list(self):
        """获取所有皮肤列表"""
        return [
            {
                "id": skin_id,
                "name": skin.name,
                "description": skin.description,
                "has_preview": skin.preview is not None
            }
            for skin_id, skin in self.skins.items()
        ]

    def get_skin(self, skin_id):
        """获取指定皮肤"""
        return self.skins.get(skin_id)

    def set_current_skin(self, skin_id):
        """设置当前皮肤"""
        if skin_id in self.skins:
            self.current_skin = self.skins[skin_id]
            self.current_skin.load_animations()
            return True
        return False

    def get_current_skin(self):
        """获取当前皮肤"""
        return self.current_skin

    def get_current_animations(self):
        """获取当前皮肤的动画"""
        if self.current_skin:
            return self.current_skin.animations
        return {}

    def get_default_skin(self):
        """获取默认皮肤（assets/images目录下的动画）"""
        default_skin = Skin("默认", self.assets_path / "images", "默认皮肤")

        # 检查默认动画
        animation_types = [
            "idle", "walk", "sleep", "play",
            "eat", "happy", "sad", "angry",
            "think", "wave"
        ]

        for anim_type in animation_types:
            # 检查各种可能的文件名
            for ext in ["gif", "png"]:
                file_path = self.assets_path / "images" / f"{anim_type}.{ext}"
                if file_path.exists():
                    default_skin.animations[anim_type] = str(file_path)
                    break

        return default_skin

    def create_skin_template(self, skin_name):
        """创建皮肤模板目录"""
        skin_path = self.skins_path / skin_name
        skin_path.mkdir(parents=True, exist_ok=True)

        # 创建info.json
        info = {
            "name": skin_name,
            "description": f"{skin_name}皮肤",
            "author": "",
            "version": "1.0"
        }

        info_path = skin_path / "info.json"
        with open(info_path, 'w', encoding='utf-8') as f:
            json.dump(info, f, ensure_ascii=False, indent=2)

        # 创建README
        readme_content = f"""# {skin_name} 皮肤

## 说明
将GIF动画文件放在此目录下。

## 需要的文件
- preview.png - 预览图 (200x200)
- idle.gif - 待机动画
- walk.gif - 走动动画
- sleep.gif - 睡觉动画
- play.gif - 玩耍动画
- eat.gif - 进食动画
- happy.gif - 开心动画
- sad.gif - 伤心动画
- angry.gif - 生气动画
- think.gif - 思考动画
- wave.gif - 打招呼动画

## 动画要求
- 格式：GIF（支持透明背景）
- 尺寸：200x200 像素
- 背景：透明
"""
        readme_path = skin_path / "README.md"
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme_content)

        return skin_path

    def delete_skin(self, skin_id):
        """删除皮肤"""
        if skin_id in self.skins:
            skin = self.skins[skin_id]
            # 删除文件
            import shutil
            shutil.rmtree(skin.path)
            del self.skins[skin_id]
            return True
        return False

    def export_skin(self, skin_id, export_path):
        """导出皮肤"""
        if skin_id in self.skins:
            skin = self.skins[skin_id]
            import shutil
            shutil.copytree(skin.path, export_path)
            return True
        return False

    def import_skin(self, import_path):
        """导入皮肤"""
        import shutil
        source = Path(import_path)
        if not source.exists():
            return False

        # 复制到skins目录
        destination = self.skins_path / source.name
        if destination.exists():
            shutil.rmtree(destination)

        shutil.copytree(source, destination)

        # 重新扫描
        self.scan_skins()
        return True
