"""
数据管理模块
管理数据的备份、恢复、迁移和导出
"""

import os
import json
import shutil
import time
from pathlib import Path
from datetime import datetime
from PyQt5.QtCore import QObject, pyqtSignal


def atomic_json_save(path, data):
    """原子写入JSON文件（写入.tmp后原子替换，失败时清理临时文件）"""
    path = Path(path)
    tmp_path = str(path) + '.tmp'
    try:
        with open(tmp_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp_path, path)
    except Exception as e:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        raise


class DataManager(QObject):
    """数据管理器"""

    # 信号
    backup_created = pyqtSignal(str)    # 备份创建信号
    data_restored = pyqtSignal(str)     # 数据恢复信号
    data_exported = pyqtSignal(str)     # 数据导出信号

    # 数据文件列表
    DATA_FILES = {
        "emotion": "data/emotion.json",
        "growth": "data/growth.json",
        "achievements": "data/achievements.json",
        "reminders": "data/reminders.json",
        "memory": "data/memory.json",
        "user_profile": "data/user_profile.json",
        "config": "config.json",
        "ai_config": "config/ai_config.json",
        "ai_brain_config": "config/ai_brain_config.json",
    }

    def __init__(self, base_path=None, parent=None):
        super().__init__(parent)

        # 基础路径
        if base_path:
            self.base_path = Path(base_path)
        else:
            self.base_path = Path(__file__).parent

        # 备份目录
        self.backup_dir = self.base_path / "backups"
        self.backup_dir.mkdir(parents=True, exist_ok=True)

    def create_backup(self, backup_name=None):
        """创建备份"""
        if backup_name is None:
            backup_name = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        backup_path = self.backup_dir / backup_name
        backup_path.mkdir(parents=True, exist_ok=True)

        # 备份数据文件
        backed_up = []
        for name, relative_path in self.DATA_FILES.items():
            source = self.base_path / relative_path
            if source.exists():
                destination = backup_path / relative_path
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, destination)
                backed_up.append(name)

        # 创建备份信息文件
        backup_info = {
            "name": backup_name,
            "timestamp": datetime.now().isoformat(),
            "files": backed_up,
            "version": "1.0",
        }

        info_path = backup_path / "backup_info.json"
        with open(info_path, 'w', encoding='utf-8') as f:
            json.dump(backup_info, f, ensure_ascii=False, indent=2)

        self.backup_created.emit(backup_name)
        return backup_name

    def restore_backup(self, backup_name):
        """恢复备份"""
        backup_path = self.backup_dir / backup_name

        if not backup_path.exists():
            print(f"[DataManager] 备份不存在: {backup_name}")
            return False

        # 读取备份信息
        info_path = backup_path / "backup_info.json"
        if not info_path.exists():
            print(f"[DataManager] 备份信息文件不存在")
            return False

        try:
            with open(info_path, 'r', encoding='utf-8') as f:
                backup_info = json.load(f)

            # 恢复文件
            restored = []
            for name in backup_info.get("files", []):
                if name in self.DATA_FILES:
                    source = backup_path / self.DATA_FILES[name]
                    destination = self.base_path / self.DATA_FILES[name]

                    if source.exists():
                        destination.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(source, destination)
                        restored.append(name)

            self.data_restored.emit(backup_name)
            return True

        except Exception as e:
            print(f"[DataManager] 恢复备份失败: {e}")
            return False

    def list_backups(self):
        """列出所有备份"""
        backups = []

        if not self.backup_dir.exists():
            return backups

        for backup_path in self.backup_dir.iterdir():
            if backup_path.is_dir():
                info_path = backup_path / "backup_info.json"
                if info_path.exists():
                    try:
                        with open(info_path, 'r', encoding='utf-8') as f:
                            backup_info = json.load(f)
                        backups.append({
                            "name": backup_path.name,
                            "timestamp": backup_info.get("timestamp", ""),
                            "files": backup_info.get("files", []),
                        })
                    except Exception:
                        backups.append({
                            "name": backup_path.name,
                            "timestamp": "未知",
                            "files": [],
                        })

        # 按时间排序
        backups.sort(key=lambda x: x.get("timestamp", ""), reverse=True)

        return backups

    def delete_backup(self, backup_name):
        """删除备份"""
        backup_path = self.backup_dir / backup_name

        if not backup_path.exists():
            return False

        try:
            shutil.rmtree(backup_path)
            return True
        except Exception as e:
            print(f"[DataManager] 删除备份失败: {e}")
            return False

    def export_data(self, export_path, data_types=None):
        """导出数据"""
        export_path = Path(export_path)
        export_path.mkdir(parents=True, exist_ok=True)

        if data_types is None:
            data_types = list(self.DATA_FILES.keys())

        exported = []
        for name in data_types:
            if name in self.DATA_FILES:
                source = self.base_path / self.DATA_FILES[name]
                if source.exists():
                    destination = export_path / self.DATA_FILES[name]
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(source, destination)
                    exported.append(name)

        # 创建导出信息文件
        export_info = {
            "timestamp": datetime.now().isoformat(),
            "files": exported,
            "version": "1.0",
        }

        info_path = export_path / "export_info.json"
        with open(info_path, 'w', encoding='utf-8') as f:
            json.dump(export_info, f, ensure_ascii=False, indent=2)

        self.data_exported.emit(str(export_path))
        return exported

    def import_data(self, import_path):
        """导入数据"""
        import_path = Path(import_path)

        if not import_path.exists():
            print(f"[DataManager] 导入路径不存在: {import_path}")
            return False

        # 读取导出信息
        info_path = import_path / "export_info.json"
        if info_path.exists():
            try:
                with open(info_path, 'r', encoding='utf-8') as f:
                    export_info = json.load(f)

                imported = []
                for name in export_info.get("files", []):
                    if name in self.DATA_FILES:
                        source = import_path / self.DATA_FILES[name]
                        destination = self.base_path / self.DATA_FILES[name]

                        if source.exists():
                            destination.parent.mkdir(parents=True, exist_ok=True)
                            shutil.copy2(source, destination)
                            imported.append(name)

                return True

            except Exception as e:
                print(f"[DataManager] 导入数据失败: {e}")
                return False
        else:
            # 尝试直接导入数据文件
            imported = []
            for name, relative_path in self.DATA_FILES.items():
                source = import_path / relative_path
                if source.exists():
                    destination = self.base_path / relative_path
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(source, destination)
                    imported.append(name)

            return len(imported) > 0

    def cleanup_old_backups(self, keep_count=5):
        """清理旧备份"""
        backups = self.list_backups()

        if len(backups) <= keep_count:
            return 0

        # 删除多余的备份
        deleted = 0
        for backup in backups[keep_count:]:
            if self.delete_backup(backup["name"]):
                deleted += 1

        return deleted

    def get_data_size(self):
        """获取数据大小"""
        total_size = 0
        file_sizes = {}

        for name, relative_path in self.DATA_FILES.items():
            file_path = self.base_path / relative_path
            if file_path.exists():
                size = file_path.stat().st_size
                file_sizes[name] = size
                total_size += size

        return {
            "total_size": total_size,
            "file_sizes": file_sizes,
            "total_size_mb": total_size / (1024 * 1024),
        }

    def get_backup_size(self):
        """获取备份总大小"""
        total_size = 0

        if self.backup_dir.exists():
            for path in self.backup_dir.rglob("*"):
                if path.is_file():
                    total_size += path.stat().st_size

        return {
            "total_size": total_size,
            "total_size_mb": total_size / (1024 * 1024),
        }

    def verify_data_integrity(self):
        """验证数据完整性"""
        results = {}

        for name, relative_path in self.DATA_FILES.items():
            file_path = self.base_path / relative_path

            if not file_path.exists():
                results[name] = {"status": "missing", "message": "文件不存在"}
                continue

            try:
                # 尝试读取JSON文件
                with open(file_path, 'r', encoding='utf-8') as f:
                    json.load(f)
                results[name] = {"status": "ok", "message": "文件正常"}
            except json.JSONDecodeError as e:
                results[name] = {"status": "corrupted", "message": f"JSON格式错误: {e}"}
            except Exception as e:
                results[name] = {"status": "error", "message": f"读取错误: {e}"}

        return results

    def repair_data(self):
        """修复数据"""
        integrity = self.verify_data_integrity()
        repaired = []

        for name, result in integrity.items():
            if result["status"] == "corrupted":
                # 尝试从备份恢复
                backups = self.list_backups()
                for backup in backups:
                    backup_path = self.backup_dir / backup["name"] / self.DATA_FILES[name]
                    if backup_path.exists():
                        try:
                            destination = self.base_path / self.DATA_FILES[name]
                            shutil.copy2(backup_path, destination)
                            repaired.append(name)
                            break
                        except Exception:
                            continue

        return repaired

    def get_status(self):
        """获取数据管理器状态"""
        data_size = self.get_data_size()
        backup_size = self.get_backup_size()
        backups = self.list_backups()

        return {
            "data_files": len(self.DATA_FILES),
            "data_size_mb": data_size["total_size_mb"],
            "backup_count": len(backups),
            "backup_size_mb": backup_size["total_size_mb"],
            "backup_dir": str(self.backup_dir),
        }


# 测试代码
if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QLabel, QPushButton, QComboBox

    app = QApplication(sys.argv)

    # 创建主窗口
    window = QMainWindow()
    window.setWindowTitle("数据管理器测试")
    window.setGeometry(100, 100, 400, 400)

    # 创建中心部件
    central = QWidget()
    layout = QVBoxLayout(central)

    # 创建数据管理器
    data_manager = DataManager()

    # 状态显示
    status_label = QLabel("数据管理器状态")
    layout.addWidget(status_label)

    # 更新状态
    def update_status():
        status = data_manager.get_status()
        status_label.setText(
            f"数据文件: {status['data_files']} | "
            f"数据大小: {status['data_size_mb']:.2f}MB | "
            f"备份数量: {status['backup_count']} | "
            f"备份大小: {status['backup_size_mb']:.2f}MB"
        )

    update_status()

    # 创建备份按钮
    def create_backup():
        name = data_manager.create_backup()
        update_status()
        status_label.setText(f"备份已创建: {name}")

    backup_btn = QPushButton("创建备份")
    backup_btn.clicked.connect(create_backup)
    layout.addWidget(backup_btn)

    # 备份列表
    backup_combo = QComboBox()
    layout.addWidget(backup_combo)

    def refresh_backups():
        backup_combo.clear()
        backups = data_manager.list_backups()
        for backup in backups:
            backup_combo.addItem(f"{backup['name']} ({backup['timestamp'][:10]})")

    refresh_backups()

    # 恢复备份按钮
    def restore_backup():
        index = backup_combo.currentIndex()
        if index >= 0:
            backups = data_manager.list_backups()
            if index < len(backups):
                if data_manager.restore_backup(backups[index]["name"]):
                    status_label.setText("备份已恢复")
                else:
                    status_label.setText("恢复失败")

    restore_btn = QPushButton("恢复备份")
    restore_btn.clicked.connect(restore_backup)
    layout.addWidget(restore_btn)

    # 验证数据按钮
    def verify_data():
        results = data_manager.verify_data_integrity()
        issues = [name for name, r in results.items() if r["status"] != "ok"]
        if issues:
            status_label.setText(f"发现问题: {', '.join(issues)}")
        else:
            status_label.setText("数据完整性验证通过")

    verify_btn = QPushButton("验证数据")
    verify_btn.clicked.connect(verify_data)
    layout.addWidget(verify_btn)

    # 刷新按钮
    refresh_btn = QPushButton("刷新")
    refresh_btn.clicked.connect(lambda: (update_status(), refresh_backups()))
    layout.addWidget(refresh_btn)

    window.setCentralWidget(central)
    window.show()

    sys.exit(app.exec())
