# EP01 ESP32 Video Render

抖音系列《我让 AI 帮我干活》第 1 期 ESP32 的视频/图文渲染脚本。

- `render.py`：1080×1440 图文卡片渲染（Pillow）
- `render_video.py`：1080×1920 竖屏视频渲染，逐帧叠字幕标题后 ffmpeg 编码

依赖：Python 3、Pillow、numpy、ffmpeg、Noto Sans CJK 字体。
素材（截图、源视频、成片）不随仓库发布，运行前把自己的 `chat-screenshot.png`、`source-demo.mp4` 放到脚本目录。
