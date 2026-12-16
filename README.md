# 史萊姆的洞穴（slimu）

AI 遊戲介紹站：每天蒐集新 AI 網頁遊戲，依類型分類、公開數據排行榜、倖存者系列專區。

- 網站：https://slimu.app/
- 收錄遊戲：304 款（繁中、英文、日文、韓文等）
- 靜態網站，GitHub Pages 部署（main 分支）
- 排行榜只用查得到的公開數據，查不到標示數據未公開

© 2026 熊半仙 版權所有

## 每日更新產生流程（封面規則）

封面優先順序（使用者定規則）：
1. 作者預覽圖：先抓遊戲作者網站的 og:image / twitter:image，驗證回應 200 且為圖片後使用。
2. 截圖服務：作者沒有預覽圖時，才用 thum.io / Microlink 截圖補，須驗證為真實遊戲畫面。
3. 都沒有或封面載入失敗：顯示 `placeholder.svg`（史萊姆工程師缺圖示意，480×270 內嵌 WebP），alt 明標「封面待補（缺圖示意，非遊戲截圖）」，不拿別的遊戲畫面冒充。卡片、焦點、排行榜、彈窗、遊戲內頁都用這張。

圖片顯示：固定長寬比容器、object-fit: cover 置中裁切，直圖/橫圖/方圖不變形；載入失敗 fallback 佔位。

## 多國語言獨立路徑（SEO/GEO）

- 繁中：`/`、簡中：`/zh-cn/`、英文：`/en/`、日文：`/ja/`、韓文：`/ko/`、法文：`/fr/`
- 每頁有對應該語言的 title/meta/og、canonical 指向自己、hreflang 互相指向各語言獨立網址（x-default 指根目錄）。
- 根目錄首次造訪依瀏覽器語言（或已記住的選擇）自動導向對應路徑；手動切換語言跳到對應路徑並記住。搜尋引擎爬蟲不導向。
- 每日同步產生流程：先更新根目錄 `index.html`（遊戲資料等），再執行 `python3 build_i18n.py` 重新產生五個語言子目錄頁與 `sitemap.xml`（含全部語言路徑），然後 snapshot-push 全部檔案（含 `en/`、`ja/`、`ko/`、`fr/`、`zh-cn/`、`build_i18n.py`）。
- 遊戲介紹翻譯維持現況：介面翻譯完整，介紹未逐款翻譯者顯示原文。

## 品牌圖（LOGO / icon / og 預覽圖）

- snapshot-push 只接受 UTF-8 文字檔、二進位圖片推不上去，Muse GitHub App 也沒有 workflows 權限（推 `.github/workflows/` 回 403），所以目前實際上站方式：
  - LOGO：`logo.svg`（內嵌去背 LOGO PNG 的 base64），header `<img src="/logo.svg">`
  - favicon：`favicon.svg`（內嵌圖示 PNG 的 base64）
  - 分享預覽圖：`og.png` 真 PNG，og:image / twitter:image 指向 `https://slimu.app/og.png`。**`og.png` 是使用者（repo 擁有者）手動上傳到 repo 的**（2026-12-15），snapshot-push 推不了二進位，所以它不在 manifest 裡；每日同步**不要刪它**，manifest 排除但 repo 保留（snapshot-push 不做刪除，排除即保留）。要換預覽圖需使用者手動重新上傳覆蓋 `og.png`。
  - `assets-src/*.b64` 是三張 PNG 的 base64 原始素材；若日後由 repo 擁有者手動加入 `.github/workflows/decode-assets.yml`（本機 slimu-site 已備好該檔），Actions 會解碼出真正的 `logo.png` / `icon.png` / `og.png`。
- 每日 snapshot-push 的 manifest **不要**包含 `logo.png`、`icon.png`、`og.png`（二進位會讓整批被拒），但要包含 `assets-src/` 與 `.github/workflows/decode-assets.yml`。
- 要換品牌圖：重新產生 `logo.svg` / `favicon.svg` / `og.html` 內嵌的 base64，並同步更新 `assets-src/`，再 snapshot-push（manifest 含這三個檔與 assets-src，不含 PNG 本體與 workflow）。

## SEO 內頁與合規頁（2026-12-15）

- 精選 40 款完整遊戲內頁：`game/<slug>/index.html`，原創內容在 `reviews.json`，由 `build_pages.py` 產生（Title 公式、VideoGame JSON-LD、相關推薦）。其餘遊戲不產生內頁，避免薄弱頁面。
- 合規頁：`about.html`、`privacy.html`、`disclaimer.html`、`contact.html`（繁中＋英文），`build_pages.py` 產生，頁尾連結。
- 專欄共 8 篇（首頁 AI 遊戲開發觀察區塊）。
- 每日流程順序：改 index.html → `python3 build_i18n.py` → `python3 build_pages.py`（重產內頁/合規頁/sitemap）→ snapshot-push。manifest 含 game/、四個合規頁、build_pages.py、reviews.json、game-slugs.json；不含 og.png 等二進位。

## 搜尋引擎提交（IndexNow）

- IndexNow key 檔：`50466a0c4baab19e32f7d1a18d9bf1a7.txt`（根目錄，內容即 key），提交至 https://api.indexnow.org/indexnow ，Bing/Yandex/Naver/Seznam 共用。每日新增遊戲後可重新 POST sitemap 全部 URL。
- Google 無公開提交 API，靠 sitemap.xml + robots.txt；Search Console 需站長本人驗證後提交 sitemap。
