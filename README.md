# Handdraw Story Video

把 7–9 幅手繪故事母圖製作成 35–45 秒竖屏短视频：先从左到右显现黑白线稿，再沿相同方向逐步填入低饱和色彩。项目包含故事配置校验、线稿提取、HyperFrames 页面生成，以及可安装的 agent skill。

![“新巴比倫灣區城 · AI 紀元頌”示例预览](examples/neo-babylon-ai-era/preview.jpg)

当前示例：[`examples/neo-babylon-ai-era`](examples/neo-babylon-ai-era/)  
成片：[`examples/neo-babylon-ai-era/renders/neo-babylon-ai-era-demo.mp4`](examples/neo-babylon-ai-era/renders/neo-babylon-ai-era-demo.mp4)

新手直接看：[中文使用方法](docs/usage.md) · [生图模型接入](docs/image-generation.md) · [固定画风提示词](docs/prompts.md)

想直接按主题批量生成：[一键成片配置](config.example.json)

## 示例：新巴比倫灣區城 · AI 紀元頌

这个 fork 将原来的豆浆故事示例替换为一个 Neo Babylon / 新巴比倫灣區城 demo：

- 5 张未来湾区城市背景图整理为 8 幕短片
- 每幕 5 秒，总长 40 秒
- 720×960、30 fps、H.264 MP4
- 同源彩色母图抽取线稿，避免线稿和填色错位
- 字幕文本是一段歌颂未来 AI 纪元文明的哲学诗词
- BGM 使用本地 `ffmpeg` 生成的 ambient placeholder tone，不依赖外部音乐素材

这个示例重点不是「炫技」，而是证明这个 repo 很适合给 Hermes Agents / Codex 类 agent 操作：素材、故事配置、线稿、HTML timeline、渲染与验证都可以被拆成可检查的文件步骤。

## 特点

- 默认 40 秒、720×960、30 fps，适合竖屏平台
- 每幕使用一张独立彩色母图，本地提取完全对齐的线稿
- 线稿和颜色统一从左向右推进，不重复调用生图模型
- 支持可选故事字幕和画面内道具文字
- 自动检查时长、重复素材、字幕行数与字号范围
- 不绑定生图服务、音乐来源或私有 API
- 适合 agent 进行端到端产线操作：写分镜、处理素材、生成页面、渲染、验证、沉淀 skill

## 环境要求

- Python 3.10+
- Node.js 18+
- FFmpeg
- [HyperFrames](https://www.npmjs.com/package/hyperframes)
- GSAP 3（通过 npm 安装，遵守其许可条款）

## 快速开始

```bash
git clone https://github.com/mkhsu2002/handdraw-ultra.git
cd handdraw-ultra
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
npm install gsap
```

1. 复制模板并填写故事：

```bash
cp templates/story-template.json story.json
```

2. 每幕只生成一张 1K 彩色母图，再提取对齐线稿：

```bash
python scripts/make_lineart.py assets/images/scene-01-color.png assets/images/scene-01-line.png
```

3. 准备 HyperFrames 目录和 GSAP：

```bash
mkdir -p hyperframes/assets/vendor
cp node_modules/gsap/dist/gsap.min.js hyperframes/assets/vendor/gsap.min.js
```

Windows PowerShell 可使用：

```powershell
New-Item -ItemType Directory -Force hyperframes/assets/vendor | Out-Null
Copy-Item node_modules/gsap/dist/gsap.min.js hyperframes/assets/vendor/gsap.min.js
```

4. 把图片和已获授权的 BGM 放到 `hyperframes/assets/`，确保路径与 `story.json` 一致，然后生成页面：

```bash
python scripts/build_story.py story.json hyperframes/index.html --check-assets
npx hyperframes check hyperframes --json
npx hyperframes render hyperframes -o renders/story-v1.mp4 --workers 1
```

不要覆盖旧成片；每次使用新的输出文件名。

## Hermes Agents 潜在用法

这个 repo 对 Hermes Agents 特别有价值，因为它天然是「可验证产线」，不是单次黑箱生成：

1. **素材分析**：agent 可读取用户给的图，决定 8 幕节奏、裁切重心和字幕位置。
2. **故事写作**：agent 可依据品牌/世界观设定生成短诗、旁白或字幕。
3. **本地处理**：agent 可用 Python/Pillow/OpenCV 裁切、调色、抽线稿，不必把素材再次上传外部服务。
4. **HTML timeline 生成**：agent 可调用 `build_story.py` 输出 HyperFrames 页面。
5. **渲染验证**：agent 可用 HyperFrames check、`ffprobe`、`blackdetect` 做实际验收。
6. **流程沉淀**：完成后可把工作流写成本地 Hermes skill，下次用一句话重跑同类短片。

换句话说：它适合把「我给你几张图，做一个示范」变成可复用、可审查、可交付的自动化工作流。少一点玄学，多一点收据。😈

## 故事配置

最小场景结构：

```json
{
  "id": "scene-1",
  "duration": 5,
  "caption_lines": ["凌晨四点，", "他总会经过那家早餐店。"],
  "line_image": "assets/images/scene-01-line.png",
  "color_image": "assets/images/scene-01-color.png",
  "crop": {"scale": 1, "x": 0, "y": 0}
}
```

完整字段和分镜规则见 [docs/story-spec.md](docs/story-spec.md)，可运行示例见 [examples/neo-babylon-ai-era/story.json](examples/neo-babylon-ai-era/story.json)。

## 画面原则

- 8 幕通常各约 5 秒，每幕必须是不同构图；demo 可用同系列背景图建立节奏，但正式成片应避免只靠裁切凑时长。
- 主体通常位于画面下方 45%–55%，保留大面积纸白留白。
- 单帧最多 2–3 人、两个关键背景锚点，避免人群、密集建筑和大块黑线。
- 字幕最多 3 行，每行不超过约 18 个中文字符。
- 音乐按故事选择，不把某一首 BGM 固定进模板。

## Codex / Hermes Skill

仓库根目录本身符合 Codex Skill 结构。可将仓库复制或链接到 `$CODEX_HOME/skills/handdraw-good-deed-story`，然后用类似“做一个 40 秒线稿逐渐上色的暖心故事”触发。

在 Hermes 里，也可以建立本地 skill 来封装同一流程：输入图像、故事设定、输出风格 → 生成 8 幕 `story.json` → 抽线稿 → build/render → 验证 MP4。

## 致谢

感谢原作者 / 原贡献者 [xiejunjie524](https://github.com/xiejunjie524) 创建 [`handdraw-story-video`](https://github.com/xiejunjie524/handdraw-story-video)，提供了清楚的手绘短片结构、线稿提取脚本、HyperFrames 生成器与 Codex Skill 思路。本 fork 的 Neo Babylon 示例是在原始工作流基础上进行的 agent-driven demo 改造。

## 素材与许可

代码以 MIT 许可发布。生成图片、字体、GSAP、音乐及其他第三方素材不自动获得 MIT 授权，使用者须遵守各自提供方和素材来源的条款。仓库不包含 API 密钥、浏览器会话、参考视频、下载音乐或完整渲染历史。
