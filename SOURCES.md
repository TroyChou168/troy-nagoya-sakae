# 主要資料來源（2026-08-21 全館重新校對）

本專案以各設施官方網站為第一來源。`data/stores.json` 每筆資料保留 `source_url`，搜尋結果可直接回官方頁複核。

## 地下街／商場

- Central Park: https://www.centralpark.co.jp/search_kana/ ｜ https://www.centralpark.co.jp/access/
- SakaeChika: https://sakaechika.com/floor-map/ ｜ https://sakaechika.com/access/
- 森之地下街: https://www.chikashin.com/town/sakae.html
- Oasis 21: https://www.sakaepark.co.jp/shops/ ｜ https://www.sakaepark.co.jp/access/
- Sunshine Sakae: https://www.sunshine-sakae.jp/floor/ ｜ https://www.sunshine-sakae.jp/access/index.html
- Maruei Galleria: https://maruei-galleria.jp/?post_type=shop&s= ｜ https://maruei-galleria.jp/access/
- SKYLE / SAKAE NOVA / MELSA: https://skyle.jp/floor/ ｜ https://skyle.jp/access/
- HAERA: https://haera.parco.jp/floor/ ｜ https://haera.parco.jp/access/
- LACHIC: https://www.lachic.jp/nagoya/shops/ ｜ https://www.lachic.jp/nagoya/access.html
- 中日大樓: https://chunichi-building.jp/shop/ ｜ https://chunichi-building.jp/access/
- 名古屋 PARCO: https://nagoya.parco.jp/floor/ ｜ https://nagoya.parco.jp/shop/?category_search=category
- 名古屋 ZERO GATE: https://zerogate.parco.jp/nagoya/
- RAYARD Hisaya-odori Park: https://mitsui-shopping-park.com/urban/hisaya/floorguide.html ｜ https://mitsui-shopping-park.com/urban/hisaya/

## 百貨／路面店

- 名古屋榮三越店鋪搜尋: https://www.mitsukoshi.mistore.jp/nagoya/shop_search.html
- 名古屋榮三越國際精品 BRAND LIST: https://www.mitsukoshi.mistore.jp/nagoya/shops/luxury/boutique.html
- 名古屋榮三越化妝品／香水 BRAND LIST: https://www.mitsukoshi.mistore.jp/nagoya/shops/beauty/cosmetics.html
- 名古屋榮三越婦人服 3F BRAND LIST: https://www.mitsukoshi.mistore.jp/nagoya/shops/women/fashion3f.html
- 名古屋榮三越紳士服／紳士雜貨: https://www.mitsukoshi.mistore.jp/nagoya/shops/men/mens.html ｜ https://www.mitsukoshi.mistore.jp/nagoya/shops/men/goods.html
- 名古屋榮三越鐘錶珠寶: https://www.mitsukoshi.mistore.jp/nagoya/shops/jewelry_watch/jewelry_watch.html
- 名古屋榮三越童裝育兒: https://www.mitsukoshi.mistore.jp/nagoya/shops/baby_kids/baby_kids.html
- 松坂屋名古屋店樓層: https://www.matsuzakaya.co.jp/nagoya/floor/
- 松坂屋名古屋店 2026 品牌名單補充: https://www.matsuzakaya.co.jp/nagoya/clearance/
- 松坂屋名古屋店餐廳／咖啡: https://www.matsuzakaya.co.jp/nagoya/restaurant/
- Apple 名古屋榮: https://www.apple.com/jp/retail/nagoyasakae/
- Don Quijote 榮本店: https://www.donki.com/store/shop_detail.php?shop_id=240

## 2026-08-21 深度補完方式

這一輪不是只補單一缺漏品牌，而是重新檢查所有已收錄設施。可穩定取得「店名＋樓層」的設施，直接依官方 floor/shop directory 重建；名古屋榮三越則把官方各部門 `BRAND LIST` 一併納入品牌搜尋，因此部分紀錄代表「該樓層部門有販售此品牌」，不一定是獨立專櫃，結果卡會以「取扱品牌／BRAND LIST」標示，避免誤導。

松坂屋正值 2026 年改裝期，官方樓層與品牌異動較大。本次以目前樓層頁、2026 品牌名單、餐廳頁與近期退店公告交叉補充；例如本館 1F Cartier 已於 2026-05-22 因改裝結束營業，因此沒有當作現行櫃位保留。

## 自動更新策略

GitHub Actions 每週執行 `scripts/update_stores.py`。PARCO 已改成逐館（東館／西館／南館／midi）、逐樓層抓官方頁，而不是只從總覽頁找連結；只有抓到的數量超過安全門檻時才替換該館資料。若官方改版、封鎖或回傳內容異常，則保留 `stores.seed.json`，避免整館資料被意外洗空。

## 2026-08-21 LACHIC 全館逐樓核對

LACHIC 改為直接以官方樓層頁作為完整名單基準，而非只保留主要品牌：

- B1F: https://www.lachic.jp/nagoya/shops/floor_b1.html
- 1F: https://www.lachic.jp/nagoya/shops/floor_01.html
- 2F: https://www.lachic.jp/nagoya/shops/floor_02.html
- 3F: https://www.lachic.jp/nagoya/shops/floor_03.html
- 4F: https://www.lachic.jp/nagoya/shops/floor_04.html
- 5F: https://www.lachic.jp/nagoya/shops/floor_05.html
- 6F: https://www.lachic.jp/nagoya/shops/floor_06.html
- 7F: https://www.lachic.jp/nagoya/shops/floor_07.html
- 8F: https://www.lachic.jp/nagoya/shops/floor_08.html

目前 LACHIC 收錄 124 筆，包含 THE NORTH FACE（5F）、MAMMUT、DENHAM、HARBS、Paul Smith、Cosme Kitchen、TENTIAL，以及 7F/8F 餐廳層完整名單。

PARCO 另以官方各館各樓層頁解析；已核對 LOWRYS FARM 西館4F、SNIDEL 西館2F。


## 2026-08-21 audit4：全館再稽核與網站實際資料修正

本次發現先前 `stores.seed.json` 已擴充，但網站實際讀取的 `stores.json` 仍是較舊版本，因此使用者即使上傳新專案，頁面店數仍可能不變。本版已將兩檔同步為同一份 **1,573 筆**資料，並在 `app.js` 對 JSON 採 `cache: no-store`＋版本參數，`index.html` 的 CSS/JS 也加版本參數，避免 Messenger／行動瀏覽器長時間沿用舊快取。

本輪重點重新核對：

- 森之地下街：按北一、北二、中央一、南一～南四共 7 區官方現行名單重建，86 筆。
- Oasis 21：補入クティエ與 2026-07-23 新開的 Morph Mosaic produced by ニッカホーム，31 筆。
- Sunshine Sakae：按現行樓層重新整理 Yodobashi、Daikoku Drug、Sky-Boat、SKE48 劇場、LAVA、診所等，12 筆。
- SKYLE／NOVA／MELSA：補 10F／11F／RF 服務與娛樂設施，現為 70 筆。
- LACHIC：B1F～8F 逐樓官方名單，124 筆；THE NORTH FACE 5F、MAMMUT 5F 等已納入。
- 中日大樓：依官方現行分類頁重建消費者可使用的店鋪／餐飲／服務，80 筆。
- PARCO：逐館逐樓頁與官方 A-Z 索引再次交叉比對，補 Eyelash Salon Blanc、SPICE UP FITNESS、世界堂、Top of the Hill、RAKERU、BAQET、Marumo kitchen、MEGRÜS、鎌倉パスタ、岡本造花店等明確漏項，並保留 BAYCREW’S 店內可搜尋品牌；另收錄官方已公告 2026/9/4～9/12 開幕的新店，合計 308 筆。
- RAYARD、HAERA、Maruei Galleria、ZERO GATE：與官方現行 floor/shop directory 交叉確認後維持既有基準。
- 三越、松坂屋：保留大量官方品牌索引與改裝期人工校對資料，不讓自動爬蟲以較小結果覆蓋。

完整館別筆數與稽核狀態見 `AUDIT_2026-08-21.md`。

- BINO 榮：官方 FLOOR GUIDE 逐樓核對，20 筆（B2F～5F）。
- Blossa：官方 Shop Guide＋Floor Guide 交叉核對，18 筆；North／South 以 zone 區分。
- SKYLE／NOVA／MELSA：再補官方 10F 的 IMMERSIVE JOURNEY 名古屋、tmc.inc，合計 72 筆。
