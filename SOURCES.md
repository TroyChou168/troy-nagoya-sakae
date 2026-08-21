# 主要資料來源（2026-08-21 校對）

本專案以各設施官方網站為第一來源。`data/stores.json` 每筆資料也保留 `source_url`，搜尋結果可直接開啟官方頁複核。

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
- 名古屋 PARCO: https://nagoya.parco.jp/floor/
- 名古屋 ZERO GATE: https://zerogate.parco.jp/nagoya/

## 百貨／路面店

- 名古屋榮三越: https://www.mitsukoshi.mistore.jp/nagoya/shops.html ｜ https://www.mitsukoshi.mistore.jp/nagoya/access.html
- 松坂屋名古屋店: https://www.matsuzakaya.co.jp/nagoya/floor/ ｜ https://www.matsuzakaya.co.jp/nagoya/access.html
- Apple 名古屋榮: https://www.apple.com/jp/retail/nagoyasakae/
- Don Quijote 榮本店: https://www.donki.com/store/shop_detail.php?shop_id=240

## 更新策略

GitHub Actions 每週會執行 `scripts/update_stores.py`。對可穩定解析的官方店鋪頁，只有在抓到的店數超過安全門檻時才替換該館資料；若官方網站改版、封鎖或回傳內容不足，則保留 `stores.seed.json`，避免網站突然變成空資料。

三越與松坂屋的全館品牌資料目前仍有相當部分以官方動態介面／樓層圖提供，因此 seed 只保證「已收錄項目」經人工核對，不宣稱涵蓋全館所有櫃位。正式出發前應使用結果卡片的官方來源再確認。
