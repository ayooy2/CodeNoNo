"""
手势识别模块 - MediaPipe Hands (tasks API)
直接检测 21 个手部关键点，判断张开/握拳
人脸不会触发，无需肤色检测
"""

import cv2
import time
import numpy as np
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
from collections import deque
from PyQt5.QtCore import QThread, pyqtSignal

# MediaPipe Hands 关键点索引
WRIST = 0
THUMB_CMC = 1
THUMB_MCP = 2
THUMB_IP = 3
THUMB_TIP = 4
INDEX_MCP = 5
INDEX_PIP = 6
INDEX_DIP = 7
INDEX_TIP = 8
MIDDLE_MCP = 9
MIDDLE_PIP = 10
MIDDLE_DIP = 11
MIDDLE_TIP = 12
RING_MCP = 13
RING_PIP = 14
RING_DIP = 15
RING_TIP = 16
PINKY_MCP = 17
PINKY_PIP = 18
PINKY_DIP = 19
PINKY_TIP = 20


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

        self.OPEN_NEED = 3    # 连续 N 帧判定为张开
        self.FIST_NEED = 3    # 连续 N 帧判定为握拳
        self.COOLDOWN = 15    # 触发后冷却帧数

        # 投票平滑（小窗口 = 更快响应）
        self._history = deque(maxlen=3)

        # MediaPipe HandLandmarker
        self._init_mediapipe()

    def _init_mediapipe(self):
        """初始化 MediaPipe HandLandmarker"""
        try:
            # 下载模型文件（如果不存在）
            import os
            model_path = os.path.join(os.path.dirname(__file__), "hand_landmarker.task")

            if not os.path.exists(model_path):
                # 使用内置模型路径或下载
                import urllib.request
                url = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task"
                self.gesture_status.emit("正在下载手部检测模型...")
                urllib.request.urlretrieve(url, model_path)
                self.gesture_status.emit("模型下载完成")

            base_options = BaseOptions(model_asset_path=model_path)
            options = vision.HandLandmarkerOptions(
                base_options=base_options,
                running_mode=vision.RunningMode.VIDEO,
                num_hands=1,
                min_hand_detection_confidence=0.8,   # 高置信度 = 高精度
                min_hand_presence_confidence=0.7,    # 高置信度 = 高精度
                min_tracking_confidence=0.6          # 高置信度 = 高精度
            )
            self.detector = vision.HandLandmarker.create_from_options(options)
            self.gesture_status.emit("MediaPipe Hands 已加载")

        except Exception as e:
            self.gesture_status.emit(f"MediaPipe 初始化失败: {e}")
            self.detector = None

    def run(self):
        self._running = True
        cap = cv2.VideoCapture(0)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        cap.set(cv2.CAP_PROP_FPS, 30)

        if not cap.isOpened():
            self.gesture_status.emit("摄像头未找到")
            return

        self.gesture_status.emit("手势检测已启动 (MediaPipe Hands)")

        smooth_result = "none"
        timestamp = 0
        window_closed = True  # 默认不显示窗口
        start_time = time.time()
        WINDOW_DURATION = 3  # 调试窗口显示时长（秒）

        while self._running:
            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)
            timestamp += 33  # ~30fps

            raw = "none"

            if self.detector:
                # 转换为 MediaPipe Image
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

                # 检测
                result = self.detector.detect_for_video(mp_image, timestamp)

                if result.hand_landmarks and len(result.hand_landmarks) > 0:
                    landmarks = result.hand_landmarks[0]
                    raw = self.classify_gesture(landmarks)
                    # 窗口未关闭时才绘制关键点（节省计算）
                    if not window_closed:
                        self.draw_landmarks(frame, landmarks)

            self._history.append(raw)
            smooth_result = self._vote()
            self.update_state(smooth_result)

            # 窗口显示（3秒后自动关闭）
            if not window_closed:
                elapsed = time.time() - start_time
                if elapsed < WINDOW_DURATION:
                    cv2.putText(frame, f"raw:{raw} smooth:{smooth_result} st:{self._prev_state}",
                                (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                    cv2.imshow("Gesture (q=close)", frame)
                else:
                    cv2.destroyAllWindows()
                    window_closed = True
                    self.gesture_status.emit("调试窗口已关闭，手势识别继续运行")

            if self._cooldown > 0:
                self._cooldown -= 1

            # 窗口关闭后只需等待一小段时间，不处理按键
            if window_closed:
                time.sleep(0.01)
            elif cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()
        self.gesture_status.emit("手势检测已停止")

    def draw_landmarks(self, frame, landmarks):
        """绘制手部关键点"""
        h, w = frame.shape[:2]
        for lm in landmarks:
            x, y = int(lm.x * w), int(lm.y * h)
            cv2.circle(frame, (x, y), 3, (0, 255, 0), -1)

    def classify_gesture(self, landmarks):
        """
        根据关键点判断张开手/握拳
        高精度判断：使用距离比例而非简单比较
        """
        fingers_up = 0

        # 大拇指：比较 x 坐标（水平伸展）
        # 伸展距离 > 关节距离 * 1.2 才算伸直
        thumb_tip = landmarks[THUMB_TIP]
        thumb_ip = landmarks[THUMB_IP]
        thumb_mcp = landmarks[THUMB_MCP]
        thumb_extend = abs(thumb_tip.x - thumb_mcp.x)
        thumb_joint = abs(thumb_ip.x - thumb_mcp.x)
        if thumb_extend > thumb_joint * 1.2:
            fingers_up += 1

        # 其他四指：使用距离比例判断
        # 计算手指伸展程度
        tip_pairs = [
            (INDEX_TIP, INDEX_PIP, INDEX_MCP),
            (MIDDLE_TIP, MIDDLE_PIP, MIDDLE_MCP),
            (RING_TIP, RING_PIP, RING_MCP),
            (PINKY_TIP, PINKY_PIP, PINKY_MCP)
        ]
        for tip_id, pip_id, mcp_id in tip_pairs:
            tip = landmarks[tip_id]
            pip = landmarks[pip_id]
            mcp = landmarks[mcp_id]

            # 计算手指长度和伸展距离
            finger_length = abs(mcp.y - pip.y)
            finger_extend = abs(tip.y - pip.y)

            # 伸展距离 > 长度的 60% 才算伸直
            if finger_extend > finger_length * 0.6 and tip.y < pip.y:
                fingers_up += 1

        # 判断
        if fingers_up >= 4:
            return "open"
        elif fingers_up <= 1:
            return "fist"
        return "none"

    def _vote(self):
        """投票平滑"""
        if not self._history:
            return "none"
        counts = {"open": 0, "fist": 0, "none": 0}
        for g in self._history:
            counts[g] = counts.get(g, 0) + 1
        return max(counts, key=counts.get)

    def update_state(self, gesture):
        """状态机：张开手 → 握拳 = 触发"""
        if self._cooldown > 0:
            return

        if gesture == "open":
            self._open_count += 1
            self._fist_count = 0
            if self._open_count >= self.OPEN_NEED:
                if self._prev_state != "open":
                    self.gesture_status.emit(">> 检测到张开手")
                self._prev_state = "open"

        elif gesture == "fist":
            if self._prev_state == "open":
                self._fist_count += 1
                if self._fist_count >= self.FIST_NEED:
                    self.gesture_detected.emit()
                    self.gesture_status.emit("触发！张开→握拳")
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
