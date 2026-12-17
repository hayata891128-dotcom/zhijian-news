# 紙間｜自用新聞雜誌

這是自用的靜態新聞閱讀頁。新聞由每日雲端排程讀取公開 RSS，首頁只顯示標題、媒體來源、發布時間與原文連結。

## 免費部署方式

1. 建立一個新的 **Public** GitHub repository（免費 GitHub Pages 通常需要公開 repository）。
2. 將此資料夾的內容直接放在 repository 根目錄，包含隱藏資料夾 `.github`。
3. 到 repository 的 **Settings → Pages**，選 **Deploy from a branch**，分支選 `main`、資料夾選 `/ (root)`，儲存。
4. 到 **Actions** 頁面，啟用 GitHub Actions；再執行一次 **Update news feed** 工作流程。首次抓取完成後，網站就會顯示新聞。
5. 頁面網址會在 **Settings → Pages** 顯示。每日台灣時間約上午 9 點，排程會重新抓取 RSS 並更新 `news.json`；排程可能因 GitHub 負載稍有延遲，也可在 Actions 手動執行更新。

## 新聞來源

- 中央社 RSS：政治、國際、地方、社會、財經、文化、生活、科技、運動。
- 公視新聞 RSS。
- Yahoo 新聞總覽 RSS 聚合來源。
- Google 新聞搜尋 RSS：加強中國／大陸旅遊、自由行、北京、上海、成都等目的地相關消息。

每則新聞會附來源、時間與原文連結。中央社 RSS 限個人非商業用途，應標示中央社來源；RSS 僅供標題、前言、文章連結和首圖，不轉載全文。分類以 RSS 類別及標題關鍵字整理，可能有少數分類不準。

## 檔案

- `index.html`：手機版新聞介面。
- `update_news.py`：RSS 擷取與分類程式。
- `.github/workflows/update-news.yml`：每日自動更新排程。
- `news.json`：排程產生的新聞資料，首次工作流程執行後建立。


