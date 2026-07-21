# 新巴比倫灣區城 · AI 紀元頌

這個示例把 5 張新巴比倫灣區城概念圖，整理成 8 幕、40 秒、720×960 的直式短片：每幕先左到右顯現線稿，再沿同方向逐步填色，並疊加一段歌頌未來 AI 紀元文明的哲學詩詞。

![preview](preview.jpg)

## 内容

- `story.json`：8 幕故事配置
- `poem.md`：完整詩詞文本
- `assets/images/scene-*-color.png`：彩色母圖裁切版
- `assets/images/scene-*-line.png`：從同一張彩色圖抽出的對齊線稿
- `assets/audio/bgm.mp3`：本地生成的簡單 ambient placeholder BGM
- `renders/neo-babylon-ai-era-demo.mp4`：示例輸出影片

## 重新生成

在仓库根目录执行：

```bash
cd examples/neo-babylon-ai-era
mkdir -p assets/vendor renders
cp ../../node_modules/gsap/dist/gsap.min.js assets/vendor/gsap.min.js
python ../../scripts/build_story.py story.json index.html --check-assets
npx hyperframes check . --json
npx hyperframes render . -o renders/neo-babylon-ai-era-demo.mp4 --workers 1
```

如果需要与本 demo 一样的字幕深色半透明底板，请在生成 `index.html` 后把 `.story-text` 样式改成深色 translucent caption plate，再执行 `hyperframes check`，确保 contrast warning 为 0。

## Hermes Agents 用法示范

这个示例展示了 Hermes Agent 可以把「世界观图片 + 设定文本 + 输出规格」串成完整产线：

1. 读取并分析用户提供的视觉素材。
2. 依据作品设定撰写短诗、字幕和 8 幕节奏。
3. 本地裁切/调色母图，不调用外部图像 API。
4. 从同一母图抽取线稿，避免线稿和颜色错位。
5. 生成 HyperFrames 页面，执行 check/render。
6. 用 `ffprobe` 与 `blackdetect` 验证输出。
7. 将可复用流程沉淀成 Hermes skill，未来可用一句话再次调用。

这不是绑定某个模型的「一键魔法」。它更像一个适合 agent 操作的可验证工作台：每一步都有文件、有检查、有可回放结果。很好，少一点玄学，多一点证据。😈
