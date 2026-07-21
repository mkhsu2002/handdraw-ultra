# 圖片生成模型串接

本儲存庫負責故事設定、線稿擷取和 HyperFrames 動畫，不綁定任何圖片生成服務，也不包含任何個人 API 網址、模型名稱或金鑰。使用者可以串接自己的供應商，只要每一幕最終輸出一張本機 PNG 彩色母圖即可。

## 設定方式

建議在專案外部或本機環境中設定：

```text
IMAGE_PROVIDER=your-provider
IMAGE_API_BASE_URL=https://your-provider.example/v1
IMAGE_API_KEY=replace_me
IMAGE_MODEL=your-image-model
IMAGE_SIZE=1024x1024
```

這些變數只是約定名稱，實際用戶端可以使用自己的設定檔或命令列參數。真實金鑰不要寫入 Git 儲存庫、`story.json` 或截圖。

## 生圖要求

每一幕先生成一張完整的低飽和彩鉛彩色圖，推薦 1K：

- 每幕必須使用不同的母圖
- 主角、服裝、髮型和關鍵道具在同一故事中保持一致
- 保留大面積紙白留白，主體通常位於畫面下方 45%–55%
- 單幀最多 2–3 人和兩個關鍵背景錨點
- 不要先單獨生成線稿，也不要用同一張圖裁切或縮放湊時長

可以透過自己的腳本、工作流程工具或供應商 SDK 呼叫模型。呼叫完成後，把結果儲存為：

```text
hyperframes/assets/images/scene-01-color.png
hyperframes/assets/images/scene-02-color.png
...
```

## 參考圖和角色一致性

需要固定畫風或角色時，把上一幕確認過的彩色圖作為參考圖傳給你的供應商，並在提示詞中明確：保持人物外觀、線條風格、留白比例和色彩限制，只改變動作、場景或道具。

不要把個人參考圖、供應商回傳的暫存回應、瀏覽器快取或 API 設定提交到公開儲存庫。可以將參考圖放在被 `.gitignore` 排除的本機目錄中。

## 從彩色圖擷取線稿

線稿必須從對應的彩色母圖在本機擷取，確保兩張圖的像素對齊：

```powershell
python scripts\make_lineart.py `
  hyperframes\assets\images\scene-01-color.png `
  hyperframes\assets\images\scene-01-line.png
```

對每一幕重複一次。不要為同一幕再呼叫一次模型生成「線稿版」，也不要自動重試覆蓋已經確認的圖片。

## 推薦批次順序

1. 寫好 7–9 幕 beat sheet。
2. 按順序一次生成一張彩色母圖。
3. 人工確認角色、鞋子、腿部、衣服和留白沒有問題。
4. 從確認後的彩色圖擷取線稿。
5. 完成全部場景後，再執行 `build_story.py` 和 HyperFrames 檢查。

模型服務的價格、速率限制、可商用範圍和圖片保留政策以各供應商目前條款為準。
