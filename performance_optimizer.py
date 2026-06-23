"""
性能优化模块
优化内存、CPU、动画性能
"""

import gc
import sys
import time
from pathlib import Path
from PyQt5.QtCore import QObject, QTimer, pyqtSignal


class PerformanceOptimizer(QObject):
    """性能优化器"""

    # 信号
    memory_warning = pyqtSignal(float)    # 内存警告
    optimization_done = pyqtSignal(str)   # 优化完成

    def __init__(self, parent=None):
        super().__init__(parent)

        # 性能监控
        self.monitor_timer = QTimer(self)
        self.monitor_timer.timeout.connect(self.monitor_performance)
        self.monitor_timer.start(30000)  # 每30秒监控

        # 优化历史
        self.optimization_history = []

        # 内存阈值（MB）
        self.memory_warning_threshold = 200
        self.memory_critical_threshold = 500

        # 上次优化时间
        self.last_optimization_time = 0
        self.optimization_interval = 300  # 5分钟

    def get_memory_usage(self):
        """获取内存使用情况"""
        try:
            import psutil
            process = psutil.Process()
            memory_info = process.memory_info()
            return {
                "rss": memory_info.rss / 1024 / 1024,  # MB
                "vms": memory_info.vms / 1024 / 1024,  # MB
                "percent": process.memory_percent(),
            }
        except ImportError:
            # psutil不可用时，使用sys.getsizeof估算
            return {
                "rss": 0,
                "vms": 0,
                "percent": 0,
                "note": "psutil不可用，无法获取准确内存信息",
            }

    def get_cpu_usage(self):
        """获取CPU使用情况"""
        try:
            import psutil
            return {
                "percent": psutil.cpu_percent(interval=0.1),
                "count": psutil.cpu_count(),
            }
        except ImportError:
            return {
                "percent": 0,
                "count": 0,
                "note": "psutil不可用，无法获取CPU信息",
            }

    def monitor_performance(self):
        """监控性能"""
        memory = self.get_memory_usage()
        cpu = self.get_cpu_usage()

        # 检查内存警告
        if memory["rss"] > self.memory_critical_threshold:
            self.memory_warning.emit(memory["rss"])
            self.optimize_memory()
        elif memory["rss"] > self.memory_warning_threshold:
            self.memory_warning.emit(memory["rss"])

        return {
            "memory": memory,
            "cpu": cpu,
        }

    def optimize_memory(self):
        """优化内存"""
        current_time = time.time()

        # 检查优化间隔
        if current_time - self.last_optimization_time < self.optimization_interval:
            return False

        self.last_optimization_time = current_time

        # 执行垃圾回收
        collected = gc.collect()

        # 记录优化
        self.optimization_history.append({
            "time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "type": "memory",
            "collected": collected,
        })

        # 限制历史记录
        if len(self.optimization_history) > 100:
            self.optimization_history = self.optimization_history[-100:]

        self.optimization_done.emit(f"内存优化完成，回收{collected}个对象")

        return True

    def optimize_animation_cache(self, cache, max_size=50):
        """优化动画缓存"""
        if len(cache) > max_size:
            # 删除最旧的缓存
            keys_to_remove = list(cache.keys())[:len(cache) - max_size]
            for key in keys_to_remove:
                del cache[key]

            self.optimization_done.emit(f"动画缓存优化，删除{len(keys_to_remove)}个缓存")

        return cache

    def get_performance_stats(self):
        """获取性能统计"""
        memory = self.get_memory_usage()
        cpu = self.get_cpu_usage()

        return {
            "memory_mb": memory.get("rss", 0),
            "memory_percent": memory.get("percent", 0),
            "cpu_percent": cpu.get("percent", 0),
            "cpu_count": cpu.get("count", 0),
            "optimization_count": len(self.optimization_history),
            "last_optimization": self.optimization_history[-1]["time"] if self.optimization_history else "无",
        }

    def get_recommendations(self):
        """获取优化建议"""
        recommendations = []

        memory = self.get_memory_usage()
        cpu = self.get_cpu_usage()

        if memory.get("rss", 0) > self.memory_warning_threshold:
            recommendations.append("内存使用过高，建议关闭不必要的功能")

        if cpu.get("percent", 0) > 80:
            recommendations.append("CPU使用过高，建议降低动画帧率")

        if not recommendations:
            recommendations.append("性能良好，无需优化")

        return recommendations

    def cleanup_resources(self):
        """清理资源"""
        # 强制垃圾回收
        gc.collect()

        # 记录
        self.optimization_history.append({
            "time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "type": "cleanup",
        })

        self.optimization_done.emit("资源清理完成")

    def get_status(self):
        """获取系统状态"""
        return {
            "memory_warning_threshold": self.memory_warning_threshold,
            "memory_critical_threshold": self.memory_critical_threshold,
            "optimization_count": len(self.optimization_history),
            "last_optimization": self.optimization_history[-1]["time"] if self.optimization_history else "无",
        }


# 测试代码
if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QLabel, QPushButton

    app = QApplication(sys.argv)

    # 创建主窗口
    window = QMainWindow()
    window.setWindowTitle("性能优化测试")
    window.setGeometry(100, 100, 400, 300)

    # 创建中心部件
    central = QWidget()
    layout = QVBoxLayout(central)

    # 创建性能优化器
    optimizer = PerformanceOptimizer()

    # 状态显示
    stats_label = QLabel("性能统计")
    stats_label.setStyleSheet("font-size: 14px; font-weight: bold;")
    layout.addWidget(stats_label)

    recommendations_label = QLabel("")
    recommendations_label.setWordWrap(True)
    layout.addWidget(recommendations_label)

    # 更新显示
    def update_display():
        stats = optimizer.get_performance_stats()
        stats_label.setText(
            f"内存: {stats['memory_mb']:.1f}MB ({stats['memory_percent']:.1f}%)\n"
            f"CPU: {stats['cpu_percent']:.1f}%\n"
            f"优化次数: {stats['optimization_count']}"
        )

        recommendations = optimizer.get_recommendations()
        recommendations_label.setText("建议:\n" + "\n".join(recommendations))

    update_display()

    # 优化按钮
    def optimize():
        optimizer.optimize_memory()
        update_display()

    optimize_btn = QPushButton("优化内存")
    optimize_btn.clicked.connect(optimize)
    layout.addWidget(optimize_btn)

    # 清理按钮
    def cleanup():
        optimizer.cleanup_resources()
        update_display()

    cleanup_btn = QPushButton("清理资源")
    cleanup_btn.clicked.connect(cleanup)
    layout.addWidget(cleanup_btn)

    # 定时更新
    update_timer = QTimer()
    update_timer.timeout.connect(update_display)
    update_timer.start(5000)

    # 连接信号
    optimizer.memory_warning.connect(
        lambda mb: print(f"内存警告: {mb:.1f}MB")
    )
    optimizer.optimization_done.connect(
        lambda msg: print(f"优化完成: {msg}")
    )

    window.setCentralWidget(central)
    window.show()

    sys.exit(app.exec())
