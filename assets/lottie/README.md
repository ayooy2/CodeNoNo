# Lottie 动画资源

本目录用于存放 Lottie 动画文件（.json 格式）。

## 文件命名规范

动画文件名需要与状态名对应：

| 文件名 | 状态 | 说明 |
|--------|------|------|
| `idle.json` | idle | 默认空闲状态 |
| `walk.json` | walk | 行走动画 |
| `happy.json` | happy | 开心动画 |
| `sad.json` | sad | 伤心动画 |
| `angry.json` | angry | 生气动画 |
| `wave.json` | wave | 招手动画 |
| `play.json` | play | 玩耍动画 |
| `think.json` | think | 思考动画 |
| `eat.json` | eat | 吃东西动画 |
| `sleep.json` | sleep | 睡觉动画 |

## 获取 Lottie 动画

### 方法 1：从 LottieFiles 下载

1. 访问 [LottieFiles](https://lottiefiles.com)
2. 搜索想要的动画（如 "cat", "pet", "character"）
3. 下载 JSON 格式
4. 重命名并放到此目录

### 方法 2：使用 DragonBones 制作

1. 下载 [DragonBones Pro](http://www.dragonbones.com/)（免费）
2. 制作骨骼动画
3. 导出为 Lottie JSON 格式
4. 放到此目录

### 方法 3：使用 After Effects

1. 安装 Bodymovin 插件
2. 在 AE 中制作动画
3. 导出为 Lottie JSON
4. 放到此目录

## 动画规格建议

- **尺寸**：200x200 像素（会自动缩放到 128x128）
- **帧率**：30 FPS
- **时长**：1-3 秒（循环播放）
- **格式**：Lottie JSON（不是 .lottie 二进制格式）

## 测试动画

运行测试脚本预览动画效果：

```bash
python test_lottie.py
```

## 当前动画

- ✅ `idle.json` - 空闲动画（示例）
- ✅ `happy.json` - 开心动画
- ✅ `sad.json` - 伤心动画
- ✅ `wave.json` - 招手动画
- ✅ `walk.json` - 行走动画
- ⬜ `angry.json` - 待添加
- ⬜ `play.json` - 待添加
- ⬜ `think.json` - 待添加
- ⬜ `eat.json` - 待添加
- ⬜ `sleep.json` - 待添加

## 注意事项

1. 文件必须是有效的 Lottie JSON 格式
2. 文件名必须与状态名完全匹配（区分大小写）
3. 如果 Lottie 文件不存在，会自动使用 GIF 动画作为备用
4. 动画会自动循环播放
