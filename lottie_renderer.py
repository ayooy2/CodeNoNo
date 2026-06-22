"""
Lottie 动画渲染器
用于在 PyQt5 中加载和播放 Lottie 动画
"""
import json
import math
from typing import Optional, List, Tuple
from PyQt5.QtCore import Qt, QTimer, QRectF, QPointF
from PyQt5.QtGui import QPainter, QImage, QPixmap, QColor, QPen, QBrush, QTransform
from PyQt5.QtWidgets import QWidget, QLabel
import numpy as np


class LottieLayer:
    """Lottie 图层"""

    def __init__(self, data: dict):
        self.data = data
        self.name = data.get("nm", "")
        self.layer_type = data.get("ty", -1)  # 0=预合成, 1=纯色, 2=图片, 4=形状, 5=文本
        self.transform = data.get("ks", {})
        self.shapes = data.get("shapes", [])
        self.assets = {}
        self.parent = data.get("parent", None)

    def get_position(self, frame: float) -> Tuple[float, float]:
        """获取图层位置"""
        pos = self.transform.get("p", {})
        if "k" in pos:
            if isinstance(pos["k"], list) and len(pos["k"]) >= 2:
                # 静态位置
                if isinstance(pos["k"][0], (int, float)):
                    return pos["k"][0], pos["k"][1]
                # 动画位置 - 简化处理，取第一帧
                return pos["k"][0].get("s", [0, 0])[0], pos["k"][0].get("s", [0, 0])[1]
        return 0, 0

    def get_scale(self, frame: float) -> Tuple[float, float]:
        """获取缩放"""
        scale = self.transform.get("s", {})
        if "k" in scale:
            if isinstance(scale["k"], list) and len(scale["k"]) >= 2:
                if isinstance(scale["k"][0], (int, float)):
                    return scale["k"][0] / 100, scale["k"][1] / 100
        return 1.0, 1.0

    def get_rotation(self, frame: float) -> float:
        """获取旋转角度"""
        rot = self.transform.get("r", {})
        if "k" in rot:
            if isinstance(rot["k"], (int, float)):
                return rot["k"]
        return 0.0

    def get_opacity(self, frame: float) -> float:
        """获取不透明度 (0-100)"""
        opacity = self.transform.get("o", {})
        if "k" in opacity:
            if isinstance(opacity["k"], (int, float)):
                return opacity["k"]
        return 100.0


class LottieAnimation:
    """Lottie 动画类"""

    def __init__(self, file_path: Optional[str] = None, json_data: Optional[dict] = None):
        """
        初始化 Lottie 动画

        Args:
            file_path: Lottie JSON 文件路径
            json_data: 直接传入 JSON 数据
        """
        if file_path:
            with open(file_path, "r", encoding="utf-8") as f:
                self.data = json.load(f)
        elif json_data:
            self.data = json_data
        else:
            raise ValueError("必须提供 file_path 或 json_data")

        # 动画元数据
        self.name = self.data.get("nm", "")
        self.version = self.data.get("v", "")
        self.frame_rate = self.data.get("fr", 30)
        self.in_point = self.data.get("ip", 0)
        self.out_point = self.data.get("op", 30)
        self.width = self.data.get("w", 100)
        self.height = self.data.get("h", 100)

        # 图层
        self.layers: List[LottieLayer] = []
        for layer_data in self.data.get("layers", []):
            self.layers.append(LottieLayer(layer_data))

        # 资源
        self.assets = {}
        for asset in self.data.get("assets", []):
            asset_id = asset.get("id", "")
            self.assets[asset_id] = asset

        # 当前帧
        self.current_frame = self.in_point
        self.total_frames = self.out_point - self.in_point

    def get_frame(self, frame: float) -> dict:
        """获取指定帧的数据（简化版）"""
        return {
            "frame": frame,
            "layers": self.layers
        }

    def next_frame(self) -> float:
        """前进到下一帧"""
        self.current_frame += 1
        if self.current_frame >= self.out_point:
            self.current_frame = self.in_point
        return self.current_frame

    def set_frame(self, frame: float):
        """设置当前帧"""
        self.current_frame = max(self.in_point, min(frame, self.out_point - 1))


class LottieRenderer:
    """Lottie 渲染器 - 在 QWidget 上渲染 Lottie 动画"""

    def __init__(self, animation: LottieAnimation, fps: int = 30):
        self.animation = animation
        self.fps = fps
        self.frame_interval = 1000 // fps
        self.current_frame = 0

        # 缓存帧
        self.frame_cache = {}
        self.cache_size = 30  # 缓存前30帧

    def render_frame(self, frame: Optional[float] = None) -> QPixmap:
        """渲染指定帧为 QPixmap"""
        if frame is None:
            frame = self.current_frame

        # 检查缓存
        frame_key = int(frame)
        if frame_key in self.frame_cache:
            return self.frame_cache[frame_key]

        # 创建图像
        image = QImage(
            self.animation.width,
            self.animation.height,
            QImage.Format_ARGB32_Premultiplied
        )
        image.fill(Qt.transparent)

        painter = QPainter(image)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)

        # 渲染所有图层
        for layer in self.animation.layers:
            self._render_layer(painter, layer, frame)

        painter.end()

        # 转换为 QPixmap
        pixmap = QPixmap.fromImage(image)

        # 缓存
        if len(self.frame_cache) < self.cache_size:
            self.frame_cache[frame_key] = pixmap

        return pixmap

    def _render_layer(self, painter: QPainter, layer: LottieLayer, frame: float):
        """渲染单个图层"""
        # 保存状态
        painter.save()

        # 获取变换
        pos_x, pos_y = layer.get_position(frame)
        scale_x, scale_y = layer.get_scale(frame)
        rotation = layer.get_rotation(frame)
        opacity = layer.get_opacity(frame)

        # 应用变换
        painter.translate(pos_x, pos_y)
        painter.scale(scale_x, scale_y)
        painter.rotate(rotation)
        painter.setOpacity(opacity / 100.0)

        # 根据图层类型渲染
        if layer.layer_type == 4:  # 形状图层
            self._render_shapes(painter, layer.shapes, frame)

        # 恢复状态
        painter.restore()

    def _render_shapes(self, painter: QPainter, shapes: list, frame: float):
        """渲染形状"""
        for shape in shapes:
            shape_type = shape.get("ty", "")

            if shape_type == "gr":  # 形状组
                self._render_shapes(painter, shape.get("it", []), frame)

            elif shape_type == "el":  # 椭圆
                self._render_ellipse(painter, shape, frame)

            elif shape_type == "rc":  # 矩形
                self._render_rect(painter, shape, frame)

            elif shape_type == "sh":  # 路径
                self._render_path(painter, shape, frame)

            elif shape_type == "fl":  # 填充
                self._apply_fill(painter, shape, frame)

            elif shape_type == "st":  # 描边
                self._apply_stroke(painter, shape, frame)

    def _render_ellipse(self, painter: QPainter, shape: dict, frame: float):
        """渲染椭圆"""
        position = shape.get("p", {}).get("k", [0, 0])
        size = shape.get("s", {}).get("k", [100, 100])

        if isinstance(position, list) and len(position) >= 2:
            x, y = position[0], position[1]
        else:
            x, y = 0, 0

        if isinstance(size, list) and len(size) >= 2:
            w, h = size[0], size[1]
        else:
            w, h = 100, 100

        from PyQt5.QtCore import QRectF
        rect = QRectF(x - w/2, y - h/2, w, h)
        painter.drawEllipse(rect)

    def _render_rect(self, painter: QPainter, shape: dict, frame: float):
        """渲染矩形"""
        position = shape.get("p", {}).get("k", [0, 0])
        size = shape.get("s", {}).get("k", [100, 100])
        roundness = shape.get("r", {}).get("k", 0)

        if isinstance(position, list) and len(position) >= 2:
            x, y = position[0], position[1]
        else:
            x, y = 0, 0

        if isinstance(size, list) and len(size) >= 2:
            w, h = size[0], size[1]
        else:
            w, h = 100, 100

        from PyQt5.QtCore import QRectF
        rect = QRectF(x - w/2, y - h/2, w, h)

        if roundness > 0:
            painter.drawRoundedRect(rect, roundness, roundness)
        else:
            painter.drawRect(rect)

    def _render_path(self, painter: QPainter, shape: dict, frame: float):
        """渲染路径"""
        # 简化实现 - 实际需要解析贝塞尔曲线
        pass

    def _apply_fill(self, painter: QPainter, shape: dict, frame: float):
        """应用填充"""
        color_data = shape.get("c", {}).get("k", [1, 1, 1, 1])
        opacity = shape.get("o", {}).get("k", 100)

        if isinstance(color_data, list) and len(color_data) >= 4:
            r = int(color_data[0] * 255)
            g = int(color_data[1] * 255)
            b = int(color_data[2] * 255)
            a = int(color_data[3] * opacity)

            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(r, g, b, a))

    def _apply_stroke(self, painter: QPainter, shape: dict, frame: float):
        """应用描边"""
        color_data = shape.get("c", {}).get("k", [1, 1, 1, 1])
        width = shape.get("w", {}).get("k", 1)
        opacity = shape.get("o", {}).get("k", 100)

        if isinstance(color_data, list) and len(color_data) >= 4:
            r = int(color_data[0] * 255)
            g = int(color_data[1] * 255)
            b = int(color_data[2] * 255)
            a = int(color_data[3] * opacity)

            pen = QPen(QColor(r, g, b, a), width)
            painter.setPen(pen)
            painter.setBrush(Qt.NoBrush)


class LottieWidget(QWidget):
    """Lottie 动画控件"""

    def __init__(self, lottie_file: str, parent=None, fps: int = 30):
        super().__init__(parent)
        self.lottie_file = lottie_file

        # 加载动画
        self.animation = LottieAnimation(file_path=lottie_file)
        self.renderer = LottieRenderer(self.animation, fps)

        # 设置窗口属性
        self.setFixedSize(self.animation.width, self.animation.height)
        self.setAttribute(Qt.WA_TranslucentBackground)

        # 动画定时器
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(1000 // fps)

        # 当前帧
        self.current_frame = 0
        self.pixmap = None

    def update_frame(self):
        """更新帧"""
        self.current_frame = self.animation.next_frame()
        self.pixmap = self.renderer.render_frame(self.current_frame)
        self.update()

    def paintEvent(self, event):
        """绘制事件"""
        if self.pixmap:
            painter = QPainter(self)
            painter.setRenderHint(QPainter.SmoothPixmapTransform)
            painter.drawPixmap(0, 0, self.pixmap)
            painter.end()

    def set_fps(self, fps: int):
        """设置帧率"""
        self.timer.setInterval(1000 // fps)

    def pause(self):
        """暂停动画"""
        self.timer.stop()

    def resume(self):
        """恢复动画"""
        self.timer.start()


# 测试代码
if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication

    app = QApplication(sys.argv)

    # 创建测试动画（如果没有 Lottie 文件，显示提示）
    try:
        widget = LottieWidget("assets/lottie/test.json")
        widget.show()
    except FileNotFoundError:
        print("请先下载 Lottie 动画文件到 assets/lottie/ 目录")
        print("推荐网站: https://lottiefiles.com")

    sys.exit(app.exec())
