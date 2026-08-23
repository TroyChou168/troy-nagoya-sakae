# 主要資料來源（2026-08-23 盤查）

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
- BINO 榮: https://bino.parco.jp/sakae/
- Blossa: https://blossa.jp/shop/
- Nadya Park: https://www.nadyapark.jp/shop/ ｜ https://www.nadyapark.jp/info/access.php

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

## 2026-08-23 盤查方式

這一輪先逐館比較目前資料與上一個完整基準，再以官方 floor/shop directory 驗證大幅減少的設施。名古屋榮三越把官方各部門 `BRAND LIST` 一併納入品牌搜尋，因此部分紀錄代表「該樓層部門有販售此品牌」，不一定是獨立專櫃，結果卡會以「取扱品牌／BRAND LIST」標示，避免誤導。

松坂屋正值 2026 年改裝期，官方樓層與品牌異動較大。本次以目前樓層頁、2026 品牌名單、餐廳頁與近期退店公告交叉補充；例如本館 1F Cartier 已於 2026-05-22 因改裝結束營業，因此沒有當作現行櫃位保留。

## 更新與驗證策略

`scripts/update_stores.py` 會嘗試讀取官方頁，但更新結果只與既有資料合併，不會因單次抓取筆數不足而整館取代。`scripts/validate_data.py` 再檢查 ID、設施引用、逐館最低筆數、文件總數及常用搜尋。GitHub Actions 僅在上傳時執行驗證，不會在背景自動改寫名單。

## LACHIC 全館逐樓核對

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

目前 LACHIC 收錄 127 筆，包含 THE NORTH FACE（5F）、MAMMUT、DENHAM、HARBS、Paul Smith、Cosme Kitchen、TENTIAL，以及 7F/8F 餐廳層完整名單。

PARCO 另以官方各館各樓層頁解析；已核對 LOWRYS FARM 西館4F、SNIDEL 西館2F。
