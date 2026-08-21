# 名古屋榮百貨品牌搜尋｜Sakae Shopping Guide

一個完全靜態、可直接放到 GitHub Pages 的「名古屋榮站～矢場町」購物攻略。輸入中文、英文或日文店名，立即顯示商場、樓層、地下街／出口與步行方式。

目前內建 **1,573 筆**可搜尋店家／品牌資料、**20 個商場／設施**（2026-08-21 全館再稽核版）。`data/stores.json` 與 `data/stores.seed.json` 已同步為同一份 1,573 筆資料；網站 JSON 採 `cache: no-store` 並使用 `20260821-final5` 版本參數，避免 GitHub Pages、Messenger、Safari 沿用舊的店數。這一輪除了逐館再比對官方樓層／A-Z／分類索引，也新增 **BINO 榮 20 筆**、**Blossa 18 筆**，PARCO 擴充至 **308 筆**、SKYLE／NOVA／MELSA 至 **72 筆**。LACHIC 仍以官方 B1F～8F 逐樓基準 **124 筆**；森之地下街 **86 筆**；中日大樓 **80 筆**。三越部分包含官方 `BRAND LIST` 的「取扱品牌」，結果會保留此性質，不冒充獨立專櫃。新版另外加入：

- 大分類快捷鍵：精品／服飾、美妝／藥妝、角色／動漫、餐飲／甜點、生活／雜貨、鞋包／飾品、3C／相機、服務／其他。
- 「A+ 大字」模式：字體、按鈕、結果卡、出口資訊一起放大，設定會記住。
- 每個搜尋結果都有「分享這家」，朋友點開網址後直接看到該店搜尋結果。
- 百貨快速定位卡改成圖像化的小地圖縮圖。
- 手機可加入主畫面，之後像 App 一樣一點就開。
- `noindex` + `robots.txt`：盡量避免被搜尋引擎收錄，適合「網址只傳親友」的半公開使用方式。

> 注意：`noindex` 不是密碼保護。知道網址的人仍然可以開啟。GitHub Pages 一般個人方案並沒有「只有拿到網址的人才能開、又不需登入」這種真正的權限模式。

## 建議的上架模式：不主動公開、但親友一點就開

這是最適合同行者分享的做法：網站本身仍可透過網址直接開，不要求 GitHub 登入，但用不容易猜的 repository 名稱，加上本站已內建的 `noindex`，降低被一般搜尋找到的機會。

例如 repository 名稱不要叫 `nagoya-guide`，可以用：

`nagoya-sakae-9x7m2k-2026`

最後網址大致會是：

`https://你的GitHub帳號.github.io/nagoya-sakae-9x7m2k-2026/`

## GitHub 網頁版上架步驟

1. 登入 GitHub。
2. 右上角 `+` → `New repository`。
3. Repository name 輸入一個較難猜的名稱，例如 `nagoya-sakae-9x7m2k-2026`。
4. 如果使用 GitHub Free，選 `Public` 最省事；如果你有 GitHub Pro，可以把原始碼 repository 設為 Private，但 Pages 網站本身仍通常是公開網址。
5. 按 `Create repository`。
6. 在空白 repository 頁面選 `uploading an existing file`。
7. 把本專案資料夾裡的 **全部內容** 拖進去。注意：要上傳 `index.html`、`style.css`、`app.js`、`assets`、`data`、`.github` 等本身，不要外面再包一層資料夾。
8. 下方按 `Commit changes`。
9. Repository → `Settings` → 左側 `Pages`。
10. `Build and deployment` → `Source` 選 `GitHub Actions`。
11. 點上方 `Actions`，等待 `Update stores and deploy GitHub Pages` 變成綠色勾勾。
12. 回 `Settings → Pages`，GitHub 會顯示正式網址。

之後你只要把那個網址丟 LINE 群組即可。

## 給同行者的最簡方式

第一次請他們點你傳的網址；網站開啟後：

- iPhone：Safari → 分享按鈕 → `加入主畫面`。
- Android：Chrome → 右上選單 → `加到主畫面`。

之後手機桌面會出現「榮購物攻略」，不用再找 LINE 訊息。

## 資料分類狀況

`data/stores.json` 每筆都有 `category` 欄位，但部分商場的官方樓層頁只提供「店名＋樓層」，所以目前有一部分紀錄仍是空白分類。新版網站會把已有分類重新整理成旅客較容易理解的 8 大類；未分類品牌仍可正常用中／英／日文搜尋、按商場找、按樓層找，不會消失。

## 資料結構

- `data/facilities.json`：商場、車站、地下街出口、走法、地圖標記。
- `data/stores.json`：網站實際讀取的店家資料。
- `data/stores.seed.json`：安全基準資料。
- `scripts/build_seed.py`：人工校對資料與中／英／日別名。
- `scripts/update_stores.py`：從官方商場頁嘗試更新店家。
- `.github/workflows/pages.yml`：每週自動更新並部署 Pages。
- `SOURCES.md`：人工校對時使用的主要官方來源。

## 本機預覽

不要直接雙擊 `index.html`，瀏覽器可能會阻擋 `fetch()` 讀 JSON。請在專案目錄執行：

```bash
python -m http.server 8000
```

然後開 `http://localhost:8000/`。

## 地圖注意事項

`assets/sakae-map.png` 是目前網站使用的底圖。你提供的原圖右上角本身標示 `Original map: Sakae Chika / Arranged map: Centrip Japan`，若要真正公開發布，仍建議確認公開使用／改作授權。本站的商場定位點與搜尋資料是 HTML/JSON 獨立資料，之後換自行繪製地圖不必重寫搜尋功能。
