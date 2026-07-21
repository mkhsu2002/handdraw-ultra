# Handdraw Story Video

把 7–9 幅手繪故事母圖製作成 35–45 秒直式短影片：先從左到右顯現黑白線稿，再沿相同方向逐步填入低飽和色彩。專案包含故事設定驗證、線稿擷取、HyperFrames 頁面生成，以及可安裝的 agent skill。

![「新巴比倫灣區城 · AI 紀元頌」範例預覽](examples/neo-babylon-ai-era/preview.jpg)

目前範例：[`examples/neo-babylon-ai-era`](examples/neo-babylon-ai-era/)

新手直接看：[中文使用方法](docs/usage.md) · [圖片生成模型串接](docs/image-generation.md) · [固定畫風提示詞](docs/prompts.md)

想直接按主題批次生成：[一鍵成片設定](config.example.json)

## 範例：新巴比倫灣區城 · AI 紀元頌

這個 fork 將原來的豆漿故事範例替換為一個 Neo Babylon / 新巴比倫灣區城 demo：

- 5 張未來灣區城市背景圖整理為 8 幕短片
- 每幕 5 秒，總長 40 秒
- 720×960、30 fps、H.264 MP4
- 同源彩色母圖擷取線稿，避免線稿和填色錯位
- 字幕文字是一段歌頌未來 AI 紀元文明的哲學詩詞
- BGM 使用本機 `ffmpeg` 生成的 ambient placeholder tone，不依賴外部音樂素材

這個範例重點不是「炫技」，而是證明這個 repo 很適合給 Hermes Agents / Codex 類 agent 操作：素材、故事設定、線稿、HTML timeline、渲染與驗證都可以拆成可檢查的檔案步驟。

## 特點

- 預設 40 秒、720×960、30 fps，適合直式影片平台
- 每幕使用一張獨立彩色母圖，在本機擷取完全對齊的線稿
- 線稿和顏色統一從左向右推進，不重複呼叫生圖模型
- 支援可選故事字幕和畫面內道具文字
- 自動檢查時長、重複素材、字幕行數與字號範圍
- 不綁定圖片生成服務、音樂來源或私有 API
- 適合 agent 進行端到端產線操作：寫分鏡、處理素材、生成頁面、渲染、驗證、沉澱 skill

## 環境要求

- Python 3.10+
- Node.js 18+
- FFmpeg
- [HyperFrames](https://www.npmjs.com/package/hyperframes)
- GSAP 3（透過 npm 安裝，遵守其許可條款）

## 快速開始

```bash
git clone https://github.com/mkhsu2002/handdraw-ultra.git
cd handdraw-ultra
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
npm install gsap
```

1. 複製模板並填寫故事：

```bash
cp templates/story-template.json story.json
```

2. 每幕只生成一張 1K 彩色母圖，再擷取對齊線稿：

```bash
python scripts/make_lineart.py assets/images/scene-01-color.png assets/images/scene-01-line.png
```

3. 準備 HyperFrames 目錄和 GSAP：

```bash
mkdir -p hyperframes/assets/vendor
cp node_modules/gsap/dist/gsap.min.js hyperframes/assets/vendor/gsap.min.js
```

Windows PowerShell 可使用：

```powershell
New-Item -ItemType Directory -Force hyperframes/assets/vendor | Out-Null
Copy-Item node_modules/gsap/dist/gsap.min.js hyperframes/assets/vendor/gsap.min.js
```

4. 把圖片和已獲授權的 BGM 放到 `hyperframes/assets/`，確保路徑與 `story.json` 一致，然後生成頁面：

```bash
python scripts/build_story.py story.json hyperframes/index.html --check-assets
npx hyperframes check hyperframes --json
npx hyperframes render hyperframes -o renders/story-v1.mp4 --workers 1
```

不要覆蓋舊成片；每次使用新的輸出檔名。

## Hermes Agents 潛在用法

這個 repo 對 Hermes Agents 特別有價值，因為它天然是「可驗證產線」，不是單次黑箱生成：

1. **素材分析**：agent 可讀取使用者提供的圖，決定 8 幕節奏、裁切重心和字幕位置。
2. **故事寫作**：agent 可依據品牌/世界觀設定生成短詩、旁白或字幕。
3. **本機處理**：agent 可用 Python/Pillow/OpenCV 裁切、調色、擷取線稿，不必把素材再次上傳外部服務。
4. **HTML timeline 生成**：agent 可呼叫 `build_story.py` 輸出 HyperFrames 頁面。
5. **渲染驗證**：agent 可用 HyperFrames check、`ffprobe`、`blackdetect` 做實際驗收。
6. **流程沉澱**：完成後可把工作流程寫成本機 Hermes skill，下次用一句話重新執行同類短片。

換句話說：它適合把「我給你幾張圖，做一個範例」變成可重複使用、可審查、可交付的自動化工作流程。少一點玄學，多一點收據。😈

## 故事設定

最小場景結構：

```json
{
  "id": "scene-1",
  "duration": 5,
  "caption_lines": ["凌晨四點，", "他總會經過那家早餐店。"],
  "line_image": "assets/images/scene-01-line.png",
  "color_image": "assets/images/scene-01-color.png",
  "crop": {"scale": 1, "x": 0, "y": 0}
}
```

完整欄位和分鏡規則請參閱 [docs/story-spec.md](docs/story-spec.md)，可執行範例請參閱 [examples/neo-babylon-ai-era/story.json](examples/neo-babylon-ai-era/story.json)。

## 畫面原則

- 8 幕通常各約 5 秒，每幕必須是不同構圖；demo 可用同系列背景圖建立節奏，但正式成片應避免只靠裁切湊時長。
- 主體通常位於畫面下方 45%–55%，保留大面積紙白留白。
- 單幀最多 2–3 人、兩個關鍵背景錨點，避免人群、密集建築和大塊黑線。
- 字幕最多 3 行，每行不超過約 18 個中文字元。
- 音樂按故事選擇，不把某一首 BGM 固定進模板。

## Codex / Hermes Skill

儲存庫根目錄本身符合 Codex Skill 結構。可將儲存庫複製或連結到 `$CODEX_HOME/skills/handdraw-good-deed-story`，然後用類似「做一個 40 秒線稿逐漸上色的暖心故事」觸發。

在 Hermes 裡，也可以建立本機 skill 來封裝同一流程：輸入圖像、故事設定、輸出風格 → 生成 8 幕 `story.json` → 擷取線稿 → build/render → 驗證 MP4。

## 致謝

感謝原作者／原貢獻者 [xiejunjie524](https://github.com/xiejunjie524) 建立 [`handdraw-story-video`](https://github.com/xiejunjie524/handdraw-story-video)，提供了清楚的手繪短片結構、線稿擷取腳本、HyperFrames 生成器與 Codex Skill 概念。本 fork 的 Neo Babylon 範例是在原始工作流程基礎上進行的 agent-driven demo 改造。

## 素材與許可

程式碼以 MIT 授權發布。生成圖片、字型、GSAP、音樂及其他第三方素材不會自動獲得 MIT 授權，使用者須遵守各自提供方和素材來源的條款。儲存庫不包含 API 金鑰、瀏覽器階段作業、參考影片、下載音樂或完整渲染歷史。
