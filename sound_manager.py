"""
音效管理模块
处理桌宠的音效播放
"""

import os
from pathlib import Path
from PyQt5.QtMultimedia import QSoundEffect
from PyQt5.QtCore import QUrl


class SoundManager:
    """音效管理器"""

    def __init__(self, assets_path):
        self.assets_path = Path(assets_path) / "sounds"
        self.enabled = True
        self.volume = 0.5  # 0.0 - 1.0
        self.sounds = {}

        # 预定义音效
        self.sound_map = {
            "click": "click.wav",
            "feed": "feed.wav",
            "play": "play.wav",
            "sleep": "sleep.wav",
            "happy": "happy.wav",
            "sad": "sad.wav",
            "drag": "drag.wav",
            "drop": "drop.wav",
            "greeting": "greeting.wav",
            "goodbye": "goodbye.wav",
        }

        # 预加载音效
        self.preload_sounds()

    def preload_sounds(self):
        """预加载所有音效"""
        for key, filename in self.sound_map.items():
            sound_path = self.assets_path / filename
            if sound_path.exists():
                effect = QSoundEffect()
                effect.setSource(QUrl.fromLocalFile(str(sound_path)))
                effect.setVolume(self.volume)
                self.sounds[key] = effect

    def play(self, sound_name):
        """播放指定音效"""
        if not self.enabled:
            return

        if sound_name in self.sounds:
            effect = self.sounds[sound_name]
            effect.setVolume(self.volume)
            effect.play()

    def set_enabled(self, enabled):
        """启用/禁用音效"""
        self.enabled = enabled

    def set_volume(self, volume):
        """设置音量 (0.0 - 1.0)"""
        self.volume = max(0.0, min(1.0, volume))

    def is_available(self):
        """检查音效系统是否可用"""
        return len(self.sounds) > 0

    def get_available_sounds(self):
        """获取可用的音效列表"""
        return list(self.sounds.keys())
