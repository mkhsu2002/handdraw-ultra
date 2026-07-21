# 使用方法

這個專案用於準備 7–9 幕手繪彩色圖片，自動擷取對應線稿，再用 HyperFrames 製作成「線稿從左到右出現、顏色從左到右填充」的直式故事影片。

## 1. 安裝環境

Windows PowerShell：

```powershell
git clone https://github.com/mkhsu2002/handdraw-ultra.git
cd handdraw-ultra
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
npm install gsap
```

還需要安裝 Node.js 18+、FFmpeg 和 HyperFrames。若 PowerShell 禁止啟用虛擬環境，可以直接使用：

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 2. 準備專案目錄

建議在儲存庫中建立獨立的工作目錄：

```powershell
New-Item -ItemType Directory -Force hyperframes\assets\images | Out-Null
New-Item -ItemType Directory -Force hyperframes\assets\audio | Out-Null
New-Item -ItemType Directory -Force hyperframes\assets\vendor | Out-Null
Copy-Item node_modules\gsap\dist\gsap.min.js hyperframes\assets\vendor\gsap.min.js
```

不要把 API 金鑰、瀏覽器資料、下載的版權音樂或以前的 MP4 成片放進 Git 儲存庫。

## 一鍵按主題生成

複製模型設定範本到本機檔案，並依照你使用的供應商填寫網址、模型名稱和環境變數名稱：

~~~
Copy-Item config.example.json config.local.json
~~~

設定圖片生成模型金鑰後，可以直接輸入主題生成 8 幕專案：

~~~
$env:IMAGE_API_KEY = "你的圖片生成模型金鑰"
python scripts/one_click.py --topic "凌晨四點的豆漿" --config config.local.json --output runs/soy-milk
~~~

如果設定了可選的文字模型，腳本會先自動生成 8 幕故事；沒有文字模型時，會使用內建的八幕因果骨架。每幕只請求一次彩色圖，然後從同一張圖本機擷取線稿。

先驗證故事設定和提示詞、不呼叫圖像模型：

~~~
python scripts/one_click.py --topic "樓下的流浪貓" --config config.local.json --output runs/dry-run --dry-run
~~~

確認素材和 HyperFrames 已安裝後，加上 `--render` 可直接輸出：

~~~
python scripts/one_click.py --topic "凌晨四點的豆漿" --config config.local.json --output runs/soy-milk --render
~~~

輸出目錄會包含 `story.json`、每幕提示詞、`hyperframes/index.html`、彩色母圖、線稿，以及啟用 `--render` 後的 `story.mp4`。預設不自動重試圖片生成，也不會覆蓋既有輸出目錄。

## 3. 建立故事設定

複製模板：

```powershell
Copy-Item templates\story-template.json story.json
```

編輯 `story.json`：

- `duration` 設定為 35–45 秒，預設 40 秒
- `scenes` 保持 7–9 幕，通常每幕 5 秒
- 每幕使用不同的 `line_image` 和 `color_image`
- 字幕最多 3 行，每行不超過約 18 個中文字元
- `bgm` 寫相對於 `hyperframes` 目錄的路徑，例如 `assets/audio/bgm.mp3`

## 4. 準備圖片並擷取線稿

每幕先準備一張 1K 彩色母圖。把彩色圖放在 `hyperframes\assets\images`，再從同一張圖本機擷取線稿：

```powershell
python scripts\make_lineart.py `
  hyperframes\assets\images\scene-01-color.png `
  hyperframes\assets\images\scene-01-line.png
```

對 8 幕分別執行一次。不要為同一幕重新生成一張「線稿圖」，否則線稿和顏色會錯位。

## 5. 放入 BGM 並生成頁面

把已經獲得授權的音樂複製為 `hyperframes\assets\audio\bgm.mp3`，然後執行：

```powershell
python scripts\build_story.py story.json hyperframes\index.html --check-assets
```

如果提示缺少素材，檢查圖片、BGM 和 `story.json` 中的路徑是否一致。

## 6. 檢查和渲染

```powershell
npx hyperframes check hyperframes\index.html --json
New-Item -ItemType Directory -Force renders | Out-Null
npx hyperframes render hyperframes\index.html `
  --output renders\story-v1.mp4 `
  --workers 1
```

每次渲染使用新的檔名，例如 `story-v2.mp4`，不要覆蓋舊成片。釋出前檢查影片是否為 720×960、約 40 秒、有音訊、沒有黑幀，且每幕都是左到右顯現和填色。

## 7. 更新到 GitHub

修改程式碼或文件後：

```powershell
git add .
git commit -m "描述本次修改"
git push
```

只提交原始碼、範本和必要的範例；生成的圖片、音訊、渲染影片預設已被 `.gitignore` 排除。
