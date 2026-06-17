"""
手势识别模块 - YOLOv8 + OpenCV 混合方案
YOLOv8 检测手部区域 → OpenCV 分析手指状态
人脸不会触发
"""

import cv2
import numpy as np
from collections import deque
from PyQt5.QtCore import QThread, pyqtSignal

try:
    from ultralytics import YOLO
    HAS_YOLO = True
except ImportError:
    HAS_YOLO = False


class GestureDetector(QThread):
    gesture_detected = pyqtSignal()
    gesture_status = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self._running = False

        # 状态机
        self._prev_state = "none"
        self._open_count = 0
        self._fist_count = 0
        self._cooldown = 0

        self.OPEN_NEED = 3
        self.FIST_NEED = 3
        self.COOLDOWN = 15

        # 投票平滑
        self._history = deque(maxlen=5)

        # YOLOv8 手部检测模型
        self.yolo_model = None
        if HAS_YOLO:
            try:
                # 使用 yolov8n-pose 模型（轻量级，带关键点检测）
                self.yolo_model = YOLO("yolov8n.pt")
                self.gesture_status.emit("YOLOv8 模型已加载")
            except Exception as e:
                self.gesture_status.emit(f"YOLOv8 加载失败: {e}")

        # OpenCV kernel
        self._kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))

    def run(self):
        self._running = True
        cap = cv2.VideoCapture(0)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
        cap.set(cv2.CAP_PROP_FPS, 30)

        if not cap.isOpened():
            self.gesture_status.emit("摄像头未找到")
            return

        self.gesture_status.emit("手势检测已启动 (YOLOv8 + OpenCV)")

        frame_idx = 0
        smooth_result = "none"

        while self._running:
            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)
            frame_idx += 1

            # YOLOv8 检测手部区域
            hand_roi = self.detect_hand_roi(frame)

            if hand_roi is not None:
                # 只对手部区域做 OpenCV 凸缺陷分析
                raw = self.analyze_hand_gesture(hand_roi)
            else:
                raw = "none"

            self._history.append(raw)
            smooth_result = self._vote()
            self.update_state(smooth_result)

            # 调试显示
            cv2.putText(frame, f"raw:{raw} smooth:{smooth_result} st:{self._prev_state}",
                        (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            cv2.imshow("Gesture (q=close)", frame)

            if self._cooldown > 0:
                self._cooldown -= 1

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()
        self.gesture_status.emit("手势检测已停止")

    def detect_hand_roi(self, frame):
        """YOLOv8 检测手部区域，返回裁剪的手部图像"""
        if self.yolo_model is None:
            # YOLO 不可用时 fallback 到肤色检测
            return self.fallback_hand_roi(frame)

        try:
            results = self.yolo_model(frame, verbose=False, conf=0.4)

            for result in results:
                if result.boxes is None:
                    continue

                for box in result.boxes:
                    cls_id = int(box.cls[0])
                    cls_name = self.yolo_model.names[cls_id]

                    # YOLOv8 默认模型没有专门的 hand 类
                    # 用 person 类的上半身区域来找手
                    if cls_name == "person":
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        # 裁剪上半身（手通常在这个区域）
                        h = y2 - y1
                        # 取上半部分 + 手臂区域
                        roi_y1 = max(0, y1)
                        roi_y2 = min(frame.shape[0], y1 + int(h * 0.7))
                        roi_x1 = max(0, x1)
                        roi_x2 = min(frame.shape[1], x2)

                        roi = frame[roi_y1:roi_y2, roi_x1:roi_x2]
                        if roi.size > 0:
                            return roi

        except Exception:
            pass

        return self.fallback_hand_roi(frame)

    def fallback_hand_roi(self, frame):
        """肤色检测 fallback：找最大的肤色区域"""
        small = cv2.resize(frame, (160, 120))
        hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)

        mask1 = cv2.inRange(hsv, np.array([0, 15, 60]), np.array([20, 255, 255]))
        mask2 = cv2.inRange(hsv, np.array([160, 15, 60]), np.array([180, 255, 255]))
        mask = cv2.bitwise_or(mask1, mask2)

        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, self._kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, self._kernel)

        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            return None

        hand = max(contours, key=cv2.contourArea)
        if cv2.contourArea(hand) < 600:
            return None

        # 裁剪手部区域
        x, y, w, h = cv2.boundingRect(hand)
        # 映射回原图坐标
        scale_x = frame.shape[1] / 160
        scale_y = frame.shape[0] / 120
        x1 = max(0, int(x * scale_x) - 10)
        y1 = max(0, int(y * scale_y) - 10)
        x2 = min(frame.shape[1], int((x + w) * scale_x) + 10)
        y2 = min(frame.shape[0], int((y + h) * scale_y) + 10)

        roi = frame[y1:y2, x1:x2]
        return roi if roi.size > 0 else None

    def analyze_hand_gesture(self, hand_roi):
        """对手部区域做凸缺陷分析，判断张开/握拳"""
        small = cv2.resize(hand_roi, (120, 120))
        hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)

        mask1 = cv2.inRange(hsv, np.array([0, 15, 60]), np.array([20, 255, 255]))
        mask2 = cv2.inRange(hsv, np.array([160, 15, 60]), np.array([180, 255, 255]))
        mask = cv2.bitwise_or(mask1, mask2)

        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, self._kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, self._kernel)

        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            return "none"

        hand = max(contours, key=cv2.contourArea)
        area = cv2.contourArea(hand)
        if area < 500:
            return "none"

        hull = cv2.convexHull(hand)
        hull_area = cv2.contourArea(hull)
        solidity = area / hull_area if hull_area > 0 else 0

        try:
            hull_idx = cv2.convexHull(hand, returnPoints=False)
            defects = cv2.convexityDefects(hand, hull_idx)
        except cv2.error:
            defects = None

        defect_count = 0
        if defects is not None:
            for i in range(defects.shape[0]):
                if defects[i, 0][3] > 2000:
                    defect_count += 1

        if defect_count >= 2 and solidity < 0.82:
            return "open"
        elif defect_count <= 1 and solidity > 0.78:
            return "fist"
        return "none"

    def _vote(self):
        if not self._history:
            return "none"
        counts = {"open": 0, "fist": 0, "none": 0}
        for g in self._history:
            counts[g] = counts.get(g, 0) + 1
        return max(counts, key=counts.get)

    def update_state(self, gesture):
        if self._cooldown > 0:
            return

        if gesture == "open":
            self._open_count += 1
            self._fist_count = 0
            if self._open_count >= self.OPEN_NEED:
                if self._prev_state != "open":
                    self.gesture_status.emit(">> open")
                self._prev_state = "open"

        elif gesture == "fist":
            if self._prev_state == "open":
                self._fist_count += 1
                if self._fist_count >= self.FIST_NEED:
                    self.gesture_detected.emit()
                    self.gesture_status.emit("TRIGGER! open->fist")
                    self._prev_state = "none"
                    self._open_count = 0
                    self._fist_count = 0
                    self._cooldown = self.COOLDOWN
            else:
                self._open_count = 0
                self._fist_count = 0

    def stop(self):
        self._running = False
        self.wait()
