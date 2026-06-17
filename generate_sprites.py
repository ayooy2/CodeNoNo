"""
桌宠动画生成器
自动生成一套可爱的像素风格GIF动画
运行: python generate_sprites.py
"""

from PIL import Image, ImageDraw, ImageFont
import os
from pathlib import Path


class SpriteGenerator:
    """像素风桌宠精灵图生成器"""

    def __init__(self, size=200, bg_color=(255, 255, 255, 0)):
        self.size = size
        self.bg_color = bg_color
        self.output_dir = Path(__file__).parent / "assets" / "images"
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def create_frame(self):
        """创建一个透明背景帧"""
        img = Image.new('RGBA', (self.size, self.size), self.bg_color)
        draw = ImageDraw.Draw(img)
        return img, draw

    def draw_body(self, draw, x=100, y=110, size=50):
        """绘制圆形身体"""
        # 身体主体（粉色圆形）
        draw.ellipse([x-size, y-size, x+size, y+size], fill=(255, 200, 210, 255), outline=(255, 150, 170, 255), width=2)

    def draw_eyes(self, draw, x=100, y=105, eye_type="open"):
        """绘制眼睛"""
        if eye_type == "open":
            # 大眼睛
            # 左眼
            draw.ellipse([x-25, y-8, x-13, y+8], fill=(50, 50, 50, 255))
            draw.ellipse([x-23, y-6, x-19, y-2], fill=(255, 255, 255, 255))  # 高光
            # 右眼
            draw.ellipse([x+13, y-8, x+25, y+8], fill=(50, 50, 50, 255))
            draw.ellipse([x+15, y-6, x+19, y-2], fill=(255, 255, 255, 255))  # 高光
        elif eye_type == "happy":
            # 开心眼（弯弯的）
            draw.arc([x-25, y-10, x-13, y+5], 200, 340, fill=(50, 50, 50, 255), width=3)
            draw.arc([x+13, y-10, x+25, y+5], 200, 340, fill=(50, 50, 50, 255), width=3)
        elif eye_type == "sleep":
            # 闭眼（横线）
            draw.line([x-25, y, x-13, y], fill=(50, 50, 50, 255), width=3)
            draw.line([x+13, y, x+25, y], fill=(50, 50, 50, 255), width=3)
        elif eye_type == "sparkle":
            # 闪亮大眼
            draw.ellipse([x-27, y-10, x-11, y+10], fill=(50, 50, 50, 255))
            draw.ellipse([x-25, y-8, x-20, y-3], fill=(255, 255, 255, 255))
            draw.ellipse([x-18, y+1, x-15, y+4], fill=(255, 255, 255, 200))
            draw.ellipse([x+11, y-10, x+27, y+10], fill=(50, 50, 50, 255))
            draw.ellipse([x+13, y-8, x+18, y-3], fill=(255, 255, 255, 255))
            draw.ellipse([x+20, y+1, x+23, y+4], fill=(255, 255, 255, 200))

    def draw_mouth(self, draw, x=100, y=125, mouth_type="smile"):
        """绘制嘴巴"""
        if mouth_type == "smile":
            draw.arc([x-10, y-5, x+10, y+8], 0, 180, fill=(80, 80, 80, 255), width=2)
        elif mouth_type == "big_smile":
            draw.arc([x-12, y-8, x+12, y+10], 0, 180, fill=(80, 80, 80, 255), width=2)
        elif mouth_type == "open":
            draw.ellipse([x-8, y-3, x+8, y+8], fill=(80, 80, 80, 255))
        elif mouth_type == "small":
            draw.arc([x-6, y-3, x+6, y+5], 0, 180, fill=(80, 80, 80, 255), width=2)
        elif mouth_type == "sleep":
            # 呼吸泡
            draw.ellipse([x+15, y-5, x+30, y+10], fill=(200, 220, 255, 180), outline=(150, 180, 255, 200), width=1)

    def draw_blush(self, draw, x=100, y=118):
        """绘制腮红"""
        draw.ellipse([x-38, y-3, x-22, y+7], fill=(255, 150, 150, 100))
        draw.ellipse([x+22, y-3, x+38, y+7], fill=(255, 150, 150, 100))

    def draw_ears(self, draw, x=100, y=60):
        """绘制猫耳"""
        # 左耳
        draw.polygon([(x-40, y+20), (x-25, y-15), (x-10, y+20)],
                     fill=(255, 200, 210, 255), outline=(255, 150, 170, 255))
        # 左耳内部
        draw.polygon([(x-35, y+15), (x-25, y-5), (x-15, y+15)],
                     fill=(255, 170, 180, 255))
        # 右耳
        draw.polygon([(x+10, y+20), (x+25, y-15), (x+40, y+20)],
                     fill=(255, 200, 210, 255), outline=(255, 150, 170, 255))
        # 右耳内部
        draw.polygon([(x+15, y+15), (x+25, y-5), (x+35, y+15)],
                     fill=(255, 170, 180, 255))

    def draw_zzz(self, draw, x=130, y=50, frame=0):
        """绘制睡觉符号 z"""
        offset = frame * 3
        draw.text((x + offset, y - offset), "z", fill=(100, 100, 200, 200))
        draw.text((x + 10 + offset, y - 15 - offset), "z", fill=(100, 100, 200, 150))
        draw.text((x + 20 + offset, y - 30 - offset), "z", fill=(100, 100, 200, 100))

    def draw_hearts(self, draw, x=100, y=60, frame=0):
        """绘制爱心"""
        offset = frame * 5
        # 小爱心用文字代替
        draw.text((x - 30, y - offset), "♥", fill=(255, 100, 120, 200))
        draw.text((x + 20, y - 10 - offset), "♥", fill=(255, 100, 120, 150))
        draw.text((x - 10, y - 20 - offset), "♥", fill=(255, 100, 120, 180))

    def draw_sparkles(self, draw, x=100, y=60, frame=0):
        """绘制闪光"""
        offset = frame * 3
        draw.text((x - 35 + offset, y - offset), "✦", fill=(255, 200, 50, 200))
        draw.text((x + 25 - offset, y - 10 + offset), "✦", fill=(255, 200, 50, 180))
        draw.text((x, y - 25 - offset), "✦", fill=(255, 200, 50, 160))

    def draw_food(self, draw, x=140, y=120):
        """绘制食物（小鱼）"""
        # 鱼身
        draw.ellipse([x, y-5, x+15, y+5], fill=(255, 180, 100, 255))
        # 鱼尾
        draw.polygon([(x+15, y), (x+22, y-8), (x+22, y+8)], fill=(255, 180, 100, 255))

    def draw_foot(self, draw, x=100, y=155, offset=0):
        """绘制小脚"""
        draw.ellipse([x-25+offset, y, x-10+offset, y+10], fill=(255, 180, 190, 255), outline=(255, 150, 170, 255))
        draw.ellipse([x+10-offset, y, x+25-offset, y+10], fill=(255, 180, 190, 255), outline=(255, 150, 170, 255))

    # ==================== 动画生成 ====================

    def generate_idle(self):
        """生成待机动画（呼吸效果）"""
        frames = []
        for i in range(4):
            img, draw = self.create_frame()
            # 身体上下浮动
            bounce = [-2, 0, 2, 0][i]
            self.draw_ears(draw, 100, 58 + bounce)
            self.draw_body(draw, 100, 110 + bounce)
            self.draw_foot(draw, 100, 155 + bounce)
            self.draw_eyes(draw, 100, 105 + bounce, "open")
            self.draw_mouth(draw, 100, 125 + bounce, "smile")
            self.draw_blush(draw, 100, 118 + bounce)
            frames.append(img)

        path = self.output_dir / "idle.gif"
        frames[0].save(path, save_all=True, append_images=frames[1:],
                       duration=500, loop=0, disposal=2, transparency=0)
        print(f"[OK] idle.gif")

    def generate_walk(self):
        """生成走动动画（左右摇摆）"""
        frames = []
        for i in range(4):
            img, draw = self.create_frame()
            offset = [-5, 0, 5, 0][i]
            foot_offset = [3, 0, -3, 0][i]
            self.draw_ears(draw, 100 + offset, 58)
            self.draw_body(draw, 100 + offset, 110)
            self.draw_foot(draw, 100 + offset, 155, foot_offset)
            self.draw_eyes(draw, 100 + offset, 105, "open")
            self.draw_mouth(draw, 100 + offset, 125, "small")
            self.draw_blush(draw, 100 + offset, 118)
            frames.append(img)

        path = self.output_dir / "walk.gif"
        frames[0].save(path, save_all=True, append_images=frames[1:],
                       duration=300, loop=0, disposal=2, transparency=0)
        print(f"[OK] generated")

    def generate_sleep(self):
        """生成睡觉动画（闭眼 + z符号）"""
        frames = []
        for i in range(4):
            img, draw = self.create_frame()
            bounce = [-1, 0, 1, 0][i]
            self.draw_ears(draw, 100, 58 + bounce)
            self.draw_body(draw, 100, 110 + bounce)
            self.draw_foot(draw, 100, 155 + bounce)
            self.draw_eyes(draw, 100, 105 + bounce, "sleep")
            self.draw_mouth(draw, 100, 125 + bounce, "sleep")
            self.draw_blush(draw, 100, 118 + bounce)
            self.draw_zzz(draw, 130, 50, i)
            frames.append(img)

        path = self.output_dir / "sleep.gif"
        frames[0].save(path, save_all=True, append_images=frames[1:],
                       duration=800, loop=0, disposal=2, transparency=0)
        print(f"[OK] generated")

    def generate_play(self):
        """生成玩耍动画（开心跳跃）"""
        frames = []
        for i in range(4):
            img, draw = self.create_frame()
            bounce = [-8, 0, -5, 0][i]
            self.draw_ears(draw, 100, 58 + bounce)
            self.draw_body(draw, 100, 110 + bounce)
            self.draw_foot(draw, 100, 155 + bounce)
            self.draw_eyes(draw, 100, 105 + bounce, "happy")
            self.draw_mouth(draw, 100, 125 + bounce, "big_smile")
            self.draw_blush(draw, 100, 118 + bounce)
            self.draw_sparkles(draw, 100, 60, i)
            frames.append(img)

        path = self.output_dir / "play.gif"
        frames[0].save(path, save_all=True, append_images=frames[1:],
                       duration=350, loop=0, disposal=2, transparency=0)
        print(f"[OK] generated")

    def generate_eat(self):
        """生成进食动画（嘴巴张合 + 小鱼）"""
        frames = []
        for i in range(4):
            img, draw = self.create_frame()
            self.draw_ears(draw, 100, 58)
            self.draw_body(draw, 100, 110)
            self.draw_foot(draw, 100, 155)
            self.draw_eyes(draw, 100, 105, "happy")
            mouth_type = ["open", "small", "open", "big_smile"][i]
            self.draw_mouth(draw, 100, 125, mouth_type)
            self.draw_blush(draw, 100, 118)
            if i < 3:
                self.draw_food(draw, 140 - i*10, 120)
            frames.append(img)

        path = self.output_dir / "eat.gif"
        frames[0].save(path, save_all=True, append_images=frames[1:],
                       duration=400, loop=0, disposal=2, transparency=0)
        print(f"[OK] generated")

    def generate_happy(self):
        """生成开心动画（爱心飘出）"""
        frames = []
        for i in range(4):
            img, draw = self.create_frame()
            bounce = [-3, 0, -3, 0][i]
            self.draw_ears(draw, 100, 58 + bounce)
            self.draw_body(draw, 100, 110 + bounce)
            self.draw_foot(draw, 100, 155 + bounce)
            self.draw_eyes(draw, 100, 105 + bounce, "sparkle")
            self.draw_mouth(draw, 100, 125 + bounce, "big_smile")
            self.draw_blush(draw, 100, 118 + bounce)
            self.draw_hearts(draw, 100, 60, i)
            frames.append(img)

        path = self.output_dir / "happy.gif"
        frames[0].save(path, save_all=True, append_images=frames[1:],
                       duration=400, loop=0, disposal=2, transparency=0)
        print(f"[OK] generated")

    def generate_sad(self):
        """生成伤心动画（低头 + 泪滴）"""
        frames = []
        for i in range(4):
            img, draw = self.create_frame()
            droop = [0, 2, 3, 2][i]
            self.draw_ears(draw, 100, 60 + droop)
            self.draw_body(draw, 100, 112 + droop)
            self.draw_foot(draw, 100, 157 + droop)
            self.draw_eyes(draw, 100, 107 + droop, "open")
            self.draw_mouth(draw, 100, 128 + droop, "small")
            self.draw_blush(draw, 100, 120 + droop)
            # 泪滴
            if i % 2 == 1:
                draw.ellipse([78, 115 + droop, 82, 122 + droop], fill=(100, 150, 255, 180))
                draw.ellipse([118, 115 + droop, 122, 122 + droop], fill=(100, 150, 255, 180))
            frames.append(img)

        path = self.output_dir / "sad.gif"
        frames[0].save(path, save_all=True, append_images=frames[1:],
                       duration=600, loop=0, disposal=2, transparency=0)
        print(f"[OK] generated")

    def generate_angry(self):
        """生成生气动画（抖动 + 怒气符号）"""
        frames = []
        for i in range(4):
            img, draw = self.create_frame()
            shake = [-3, 3, -2, 2][i]
            self.draw_ears(draw, 100 + shake, 58)
            self.draw_body(draw, 100 + shake, 110)
            self.draw_foot(draw, 100 + shake, 155)
            self.draw_eyes(draw, 100 + shake, 105, "open")
            self.draw_mouth(draw, 100 + shake, 125, "open")
            # 怒气符号
            draw.text((130 + shake, 50), "💢", fill=(255, 50, 50, 200))
            frames.append(img)

        path = self.output_dir / "angry.gif"
        frames[0].save(path, save_all=True, append_images=frames[1:],
                       duration=300, loop=0, disposal=2, transparency=0)
        print(f"[OK] generated")

    def generate_think(self):
        """生成思考动画（手托下巴）"""
        frames = []
        for i in range(4):
            img, draw = self.create_frame()
            self.draw_ears(draw, 100, 58)
            self.draw_body(draw, 100, 110)
            self.draw_foot(draw, 100, 155)
            self.draw_eyes(draw, 100, 105, "open")
            self.draw_mouth(draw, 100, 125, "small")
            self.draw_blush(draw, 100, 118)
            # 思考泡泡
            offset = i * 2
            draw.ellipse([135, 45 - offset, 150, 55 - offset], fill=(220, 220, 255, 150))
            draw.ellipse([145, 30 - offset, 155, 38 - offset], fill=(220, 220, 255, 120))
            draw.ellipse([150, 18 - offset, 158, 24 - offset], fill=(220, 220, 255, 90))
            frames.append(img)

        path = self.output_dir / "think.gif"
        frames[0].save(path, save_all=True, append_images=frames[1:],
                       duration=600, loop=0, disposal=2, transparency=0)
        print(f"[OK] think.gif")

    def generate_wave(self):
        """生成打招呼动画（挥手）"""
        frames = []
        for i in range(4):
            img, draw = self.create_frame()
            self.draw_ears(draw, 100, 58)
            self.draw_body(draw, 100, 110)
            self.draw_foot(draw, 100, 155)
            self.draw_eyes(draw, 100, 105, "happy")
            self.draw_mouth(draw, 100, 125, "big_smile")
            self.draw_blush(draw, 100, 118)
            # 挥手小手
            arm_offset = [-10, 0, 10, 0][i]
            draw.ellipse([145, 95 + arm_offset, 165, 110 + arm_offset],
                        fill=(255, 200, 210, 255), outline=(255, 150, 170, 255))
            frames.append(img)

        path = self.output_dir / "wave.gif"
        frames[0].save(path, save_all=True, append_images=frames[1:],
                       duration=350, loop=0, disposal=2, transparency=0)
        print(f"[OK] generated")

    def generate_all(self):
        """生成所有动画"""
        print("=" * 40)
        print("  超能NoNo桌宠 - 动画生成器")
        print("=" * 40)
        print()

        self.generate_idle()
        self.generate_walk()
        self.generate_sleep()
        self.generate_play()
        self.generate_eat()
        self.generate_happy()
        self.generate_sad()
        self.generate_angry()
        self.generate_think()
        self.generate_wave()

        print()
        print("=" * 40)
        print(f"  全部生成完成！")
        print(f"  输出目录: {self.output_dir}")
        print("=" * 40)


def main():
    generator = SpriteGenerator(size=200)
    generator.generate_all()


if __name__ == "__main__":
    main()
