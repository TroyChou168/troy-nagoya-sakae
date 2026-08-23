import json, re, unicodedata
from pathlib import Path

try:
    from pykakasi import kakasi
    KAKASI = kakasi()
except Exception:
    KAKASI = None

ROOT = Path(__file__).resolve().parents[1]

def romanize_ja(value):
    if not value or re.search(r"[A-Za-z]", value) or not KAKASI:
        return value if value and re.search(r"[A-Za-z]", value) else ""
    try:
        return " ".join(x["hepburn"] for x in KAKASI.convert(value)).strip()
    except Exception:
        return ""

ALIASES = {
    # common Traditional Chinese / English aliases
    "無印良品": ["MUJI", "无印良品"],
    "マツモトキヨシ": ["Matsumoto Kiyoshi", "松本清", "松本清藥妝", "松本清药妆"],
    "薬マツモトキヨシ": ["Matsumoto Kiyoshi", "松本清", "松本清藥妝"],
    "ザ・ダイソー": ["DAISO", "大創", "大创"],
    "ダイソー、スリーピー、スタンダードプロダクツ": ["DAISO", "大創", "THREEPPY", "Standard Products"],
    "ユニクロ": ["UNIQLO", "優衣庫", "优衣库"],
    "ジーユー": ["GU", "極優", "极优"],
    "オニツカタイガー": ["Onitsuka Tiger", "鬼塚虎"],
    "栄ロフト": ["Sakae Loft", "LOFT", "Loft 榮", "Loft 栄"],
    "Zoff": ["Zoff 眼鏡", "佐芙"],
    "Aesop": ["伊索", "Aesop Nagoya"],
    "成城石井": ["Seijo Ishii", "成城石井超市"],
    "テスラ名古屋栄": ["Tesla Nagoya Sakae", "Tesla", "特斯拉"],
    "テスラ　デリバリーセンター名古屋": ["Tesla Delivery Center Nagoya", "Tesla", "特斯拉"],
    "G-SHOCK STORE NAGOYA": ["G-SHOCK", "Casio G-Shock", "卡西歐 G-SHOCK"],
    "スターバックス": ["Starbucks", "星巴克"],
    "スターバックス コーヒー": ["Starbucks", "星巴克"],
    "TULLY’S COFFEE": ["Tully's Coffee", "Tullys"],
    "ゴンチャ": ["Gong cha", "貢茶", "贡茶"],
    "サーティワン アイスクリーム": ["Baskin-Robbins", "31 Ice Cream", "31冰淇淋"],
    "セブン-イレブン": ["7-Eleven", "7-11", "Seven Eleven"],
    "セブン-イレブン名古屋栄森の地下街": ["7-Eleven", "7-11"],
    "ファミリーマート 中日ビル店": ["FamilyMart", "全家便利商店", "全家"],
    "ケンタッキーフライドチキン": ["KFC", "Kentucky Fried Chicken", "肯德基"],
    "ミスタードーナツ": ["Mister Donut", "Mister Donuts", "MODO", "甜甜圈"],
    "コメダ珈琲店": ["Komeda Coffee", "客美多咖啡"],
    "ジェリコ堂byKOMEDA": ["Jerico-do by KOMEDA", "Komeda", "客美多"],
    "ビアードパパの作りたて工房": ["Beard Papa", "Beard Papa's", "泡芙"],
    "キャンドゥ": ["Can Do", "CanDo", "百元商店"],
    "ABC-MART": ["ABC MART", "ABC-MART"],
    "3COINS+plus": ["3COINS", "3 Coins"],
    "L.L.Bean": ["LL Bean", "L.L. Bean"],
    "ブックオフスーパーバザー": ["BOOKOFF SUPER BAZAAR", "BookOff"],
    "タワーレコードカフェ": ["Tower Records Cafe", "Tower Records"],
    "イシバシ楽器": ["Ishibashi Music", "Ishibashi"],
    "ニトリEXPRESS": ["Nitori EXPRESS", "宜得利", "Nitori"],
    "楽天モバイル": ["Rakuten Mobile", "樂天行動", "乐天移动"],
    "HMV": ["HMV Sakae", "HMV Japan"],
    "ポケモンセンターナゴヤ": ["Pokemon Center Nagoya", "Pokémon Center Nagoya", "寶可夢中心名古屋", "宝可梦中心名古屋"],
    "KIDDY LAND": ["Kiddy Land", "奇蒂樂園"],
    "タワーレコード": ["Tower Records", "淘兒唱片", "淘儿唱片"],
    "BAYCREW'S STORE": ["Baycrews Store", "BAYCREWS"],
    "ヨウジヤマモト": ["Yohji Yamamoto", "山本耀司"],
    "Eggs 'n Things": ["Eggs n Things", "Eggs & Things"],
    "Gong cha": ["貢茶", "贡茶"],
    "SUBWAY": ["Subway", "賽百味", "赛百味"],
    "HARBS": ["Harbs", "HARBS蛋糕"],
    "ブルーボトルコーヒー": ["Blue Bottle Coffee", "藍瓶咖啡", "蓝瓶咖啡"],
    "ガーミンストア名古屋": ["Garmin Store Nagoya", "Garmin", "佳明"],
    "HOKA": ["Hoka One One", "HOKA"],
    "モルトンブラウン 中日ビル店": ["Molton Brown", "MOLTON BROWN"],
    "RED WING SHOE STORE NAGOYA CHUNICHI BLDG": ["Red Wing", "Red Wing Shoes", "紅翼"],
    "Paraboot名古屋栄店": ["Paraboot", "Paraboot Nagoya Sakae"],
    "HARUTA 中日ビル店": ["HARUTA"],
    "金子眼鏡店": ["Kaneko Optical", "金子眼鏡", "金子眼镜"],
    "TWG Tea 名古屋栄": ["TWG Tea", "TWG"],
    "中川政七商店": ["Nakagawa Masashichi Shoten", "中川政七商店"],
    "MONOLITH NAGOYA": ["Monolith", "MONOLITH"],
    "モンベル 名古屋栄店": ["mont-bell", "Montbell", "夢貝爾", "梦贝尔"],
    "フェイスレコード 名古屋": ["Face Records Nagoya", "Face Records"],
    "文喫 栄": ["Bunkitsu Sakae", "文喫"],
    "マツモトキヨシ 中日ビル店": ["Matsumoto Kiyoshi", "松本清"],
    "ドラゴンズストア サカエ": ["Dragons Store Sakae", "中日龍商店"],
    "ジブリがいっぱい どんぐり共和国": ["Donguri Republic", "Ghibli Donguri Republic", "橡子共和國", "吉卜力橡子共和國"],
    "ハリー・ポッター　マホウドコロ": ["Harry Potter Mahou Dokoro", "Harry Potter", "哈利波特"],
    "ハニーズ": ["Honeys"],
    "アレックスコンフォート": ["Alex Comfort"],
    "ガチャガチャの森": ["Gacha Gacha no Mori", "扭蛋之森"],
    "ガールズミニョン": ["Girls Mignon"],
    "PLAZA": ["Plaza", "PLAZA 雜貨"],
    "CHARLES & KEITH": ["Charles and Keith", "小CK"],
    "OWNDAYS": ["Owndays", "OWNDAYS眼鏡"],
    "ASICS Walking": ["ASICS", "亞瑟士", "亚瑟士"],
    "カメラのキタムラ": ["Camera no Kitamura", "Kitamura Camera"],
    "#C-pla": ["C-pla", "Cpla", "扭蛋"],
    "BEAMS": ["Beams", "必姆斯"],
    "UNITED ARROWS": ["United Arrows", "UA"],
    "Deuxième Classe": ["Deuxieme Classe"],
    "Dolce & Gabbana": ["Dolce and Gabbana", "D&G", "杜嘉班納", "杜嘉班纳"],
    "Burberry": ["BURBERRY", "博柏利"],
    "Comme des Garçons": ["Comme des Garcons", "CDG", "川久保玲"],
    "kolor": ["KOLOR"],
    "Marni": ["MARNI", "瑪尼"],
    "Maison Margiela Fragrances": ["Maison Margiela", "Margiela", "馬吉拉", "马吉拉"],
    "Ron Herman": ["RON HERMAN"],
    "Il Bisonte": ["IL BISONTE", "義大利野牛"],
    "Chrome Hearts": ["Chrome Hearts", "克羅心", "克罗心"],
    "MM6 Maison Margiela": ["MM6", "Maison Margiela"],
    "BLACK COMME des GARÇONS": ["Black Comme des Garcons", "BLACK CDG"],
    "John Masters Organics": ["john masters organics", "JMO"],
    "Tiffany & Co.": ["Tiffany", "蒂芙尼"],
    "Patek Philippe": ["Patek Philippe", "百達翡麗", "百达翡丽"],
    "Boucheron": ["BOUCHERON", "寶詩龍", "宝诗龙"],
    "Berluti": ["BERLUTI", "伯爾魯帝", "伯尔鲁帝"],
    "Loewe": ["LOEWE", "羅意威", "罗意威"],
    "Akris": ["AKRIS"],
    "Chloé": ["Chloe", "蔻依"],
    "The Row": ["THE ROW"],
    "Saint Laurent": ["YSL", "Saint Laurent Paris", "聖羅蘭", "圣罗兰"],
    "Giorgio Armani": ["Armani", "Giorgio Armani", "亞曼尼", "阿玛尼"],
    "Jil Sander": ["JIL SANDER", "吉爾桑達", "吉尔桑达"],
    "Stella McCartney": ["STELLA MCCARTNEY"],
    "Stone Island": ["STONE ISLAND", "石島", "石岛"],
    "Celine": ["CELINE", "思琳"],
    "Sergio Rossi": ["SERGIO ROSSI"],
    "Tom Ford": ["TOM FORD", "湯姆福特", "汤姆福特"],
    "Thom Browne": ["THOM BROWNE", "湯姆布朗", "汤姆布朗"],
    "Balenciaga": ["BALENCIAGA", "巴黎世家"],
    "Foxey": ["FOXEY"],
    "Bottega Veneta": ["BOTTEGA VENETA", "BV", "葆蝶家"],
    "Maison Margiela": ["Margiela", "馬吉拉", "马吉拉"],
    "alexanderwang": ["Alexander Wang", "王大仁"],
    "JIMMY CHOO": ["Jimmy Choo", "周仰杰"],
    "KENZO": ["Kenzo", "高田賢三", "高田贤三"],
    "LEMAIRE": ["Lemaire"],
    "MANOLO BLAHNIK": ["Manolo Blahnik", "莫羅伯拉尼克"],
    "PRADA": ["Prada", "普拉達", "普拉达"],
    "PUCCI": ["Emilio Pucci", "Pucci"],
    "Rick Owens": ["RICK OWENS", "暗黑之王"],
    "sacai": ["Sacai", "阿部千登勢"],
    "Ami Paris": ["AMI", "Ami Alexandre Mattiussi", "愛心A"],
    "Emporio Armani": ["EA", "Emporio Armani", "安普里奧阿瑪尼"],
    "BONAVENTURA": ["Bonaventura"],
    "ADORE": ["Adore"],
    "ANAYI LA PLACE": ["ANAYI", "Anayi La Place"],
    "BEIGE,": ["BEIGE", "Beige"],
    "BLANC IRIS": ["Blanc Iris"],
    "Cartier": ["カルティエ", "卡地亞", "卡地亚"],
    "CHANEL": ["Chanel", "シャネル", "香奈兒", "香奈儿"],
    "HERMÈS": ["Hermes", "エルメス", "愛馬仕", "爱马仕"],
    "LOUIS VUITTON": ["Louis Vuitton", "ルイ・ヴィトン", "LV", "路易威登"],
    "アークテリクス": ["Arc'teryx", "Arcteryx", "始祖鳥", "始祖鸟"],
    "DESCENTE": ["Descente", "迪桑特"],
    "Snow Peak": ["Snowpeak", "雪峰"],
    "agnès b.": ["Agnes b", "Agnes b."],
    "ECCO": ["Ecco", "愛步", "爱步"],
    "Clarks Originals": ["Clarks", "其樂", "其乐"],
    "PIERRE MARCOLINI": ["Pierre Marcolini", "皮耶馬可里尼", "皮埃尔马科里尼"],
    "スターバックス リザーブ® カフェ": ["Starbucks Reserve Cafe", "Starbucks Reserve", "星巴克臻選", "星巴克臻选"],
    "炭焼 うな富士": ["Unagi Fuji", "Unafuji", "鰻富士", "鳗富士"],
    "炭焼 うな富士 栄店": ["Unagi Fuji", "Unafuji", "鰻富士", "鳗富士"],
    "Mr. CHEESECAKE": ["Mr Cheesecake", "起司蛋糕", "芝士蛋糕"],
    "ドン・キホーテ 栄三丁目店": ["Don Quijote Sakae 3-chome", "Donki", "DON DON DONKI", "唐吉訶德", "唐吉诃德"],
    "ジャンプショップ名古屋店": ["JUMP SHOP Nagoya", "Jump Shop", "JUMP SHOP", "少年JUMP", "少年Jump", "週刊少年Jump"],
    "チャールズ＆キース": ["CHARLES & KEITH", "Charles and Keith", "小CK"],
    "リーバイス®ストア": ["Levi's", "Levis", "Levi Strauss", "李維斯"],
    "Yogibo Store": ["Yogibo", "優格寶"],
    "BANANA REPUBLIC": ["Banana Republic"],
    "トイズキング": ["Toys King", "TOYS KING"],
    "プリキュア プリティストア": ["Pretty Cure Pretty Store", "Precure Pretty Store", "光之美少女商店"],
    "まじかるちいかわストア": ["Magical Chiikawa Store", "Chiikawa", "吉伊卡哇", "吉伊卡哇商店"],
    "むにゅぐるみパティオ": ["Munyugurumi Patio"],
    "mofusand もふもふストア@名古屋PARCO": ["mofusand Store Nagoya PARCO", "mofusand", "貓福珊迪"],
    "TORCH TORCH": ["Torch Torch"],
    "KIRBY’S PUPUPU MARKET": ["Kirby's Pupupu Market", "Kirby", "星之卡比", "卡比"],
    "コウペンちゃんのおみせやさん": ["Koupen-chan Shop", "Koupenchan", "正能量企鵝"],
    "スヌーピータウンショップ": ["Snoopy Town Shop", "Snoopy", "史努比"],
    "すみっコぐらしSHOP": ["Sumikkogurashi Shop", "Sumikko Gurashi", "角落生物"],
    "Sailor Moon store -petite-": ["Sailor Moon Store", "Sailor Moon", "美少女戰士"],
    "ちいかわらんど": ["Chiikawa Land", "Chiikawa", "吉伊卡哇樂園", "吉伊卡哇"],
    "miffy style": ["Miffy Style", "Miffy", "米菲兔", "米菲"],
    "リラックマストア": ["Rilakkuma Store", "Rilakkuma", "拉拉熊", "鬆弛熊"],
    "アニメイト": ["Animate", "安利美特"],
    "ファンタジー ヴィレッジ": ["Fantasy Village"],
    "MEDICOM TOY PLUS NAGOYA": ["Medicom Toy Plus Nagoya", "MEDICOM TOY"],
    "ちいかわラーメン 豚": ["Chiikawa Ramen Buta", "Chiikawa Ramen", "吉伊卡哇拉麵", "吉伊卡哇拉面"],
    "ちいかわ焼き": ["Chiikawa Yaki", "Chiikawa", "吉伊卡哇燒", "吉伊卡哇"],
    "ゴジラ・ストアNagoya": ["Godzilla Store Nagoya", "Godzilla Store", "哥吉拉商店", "哥斯拉商店"],
    "仮面ライダーストア名古屋": ["Kamen Rider Store Nagoya", "Kamen Rider Store", "假面騎士商店"],
    "クレヨンしんちゃんオフィシャルショップ アクションデパート名古屋店": ["Crayon Shin-chan Official Shop", "Crayon Shinchan", "蠟筆小新", "蜡笔小新"],
    "ONE PIECE 麦わらストア名古屋店": ["ONE PIECE Mugiwara Store Nagoya", "Mugiwara Store", "海賊王草帽商店", "航海王草帽商店"],
    "シルバニアファミリー森のお家Premium": ["Sylvanian Families", "Sylvanian Families Premium", "森林家族"],
    "にしむらゆうじ購買部本店名古屋": ["Yuji Nishimura Shop Nagoya", "Nishimura Yuji"],
    "ムラサキヤ": ["Murasakiya"],
    "にぎりたて サカエチカ店": ["Nigirita-te SakaeChika", "Nigirita-te"],
    "とんかつ新宿さぼてん": ["Tonkatsu Shinjuku Saboten", "Saboten", "新宿勝博殿"],
    "牛たん焼き 仙台辺見": ["Gyutan Sendai Henmi", "Sendai Henmi", "仙台牛舌"],
    "蕎麦いまゐ サカエチカ店": ["Soba Imai SakaeChika", "Soba Imai"],
    "タリーズコーヒー サカエチカ店": ["Tully's Coffee SakaeChika", "Tullys Coffee", "TULLY'S COFFEE"],
    "妙香園": ["Myokoen", "妙香園"],
    "妙香園 MYOKOEN TEA STORE": ["MYOKOEN TEA STORE", "Myokoen", "妙香園"],
    "ヱビスバー サカエチカ店": ["YEBISU BAR SakaeChika", "Yebisu Bar", "惠比壽酒吧"],
    "すき家": ["Sukiya", "食其家"],
    "卵と私 栄店": ["Tamago to Watashi Sakae", "Egg & Me"],
    "サンドイッチハウス メルヘン": ["Sandwich House Marchen", "Marchen"],
    "ドトールコーヒーショップ": ["Doutor Coffee", "DOUTOR"],
    "えびのや サカエチカ店": ["Ebinoya SakaeChika", "Ebinoya"],
    "カルディコーヒーファーム": ["KALDI Coffee Farm", "KALDI", "卡爾迪"],
    "だし茶漬け+肉うどん えん 名古屋サカエチカ店": ["Dashi Chazuke En", "En SakaeChika"],
    "東鮓本店 サカエチカ店": ["Azumazushi SakaeChika", "Azumazushi"],
    "鶏三和": ["Tori Sanwa", "雞三和", "鸡三和"],
    "リンツ ショコラ ブティック": ["Lindt Chocolate Boutique", "Lindt", "瑞士蓮", "瑞士莲"],
    "d garden 名古屋栄店": ["d garden Nagoya Sakae", "docomo", "DOCOMO"],
    "ドコモ iPhone/ iPadリペアコーナー": ["docomo iPhone iPad Repair", "DOCOMO Repair"],
    "アマノ サカエチカ店": ["Amano SakaeChika", "Amano Drug", "AMANO"],
    "調剤薬局アマノ": ["Amano Pharmacy", "AMANO Pharmacy"],
    "オリンピア": ["Olympia", "OLYMPIA"],
    "星乃珈琲店": ["Hoshino Coffee", "星乃咖啡"],
    "ゴンチャ サカエチカ店": ["Gong cha SakaeChika", "Gong cha", "貢茶", "贡茶"],
    "大和屋守口漬総本家": ["Yamatoya Moriguchizuke", "Yamatoya"],
    "絹屋サカエチカ店": ["Kinuya SakaeChika", "Kinuya"],
    "Cupping Room @ caffe bontain サカエチカ店": ["Cupping Room", "caffe bontain", "Cafe Bontain"],
    "tutuanna GRANDE": ["tutuanna GRANDE", "tutuanna", "趣趣安娜"],
    "マドラス 栄地下店": ["madras SakaeChika", "madras"],
    "madras REPAIR": ["madras Repair", "Madras Repair"],
    "眼鏡市場 サカエチカ店": ["Megane Ichiba SakaeChika", "Megane Ichiba", "眼鏡市場"],
    "ＪＩＮＳ": ["JINS", "JINS眼鏡"],
    "Lattice": ["Lattice", "Lattice飾品"],
    "イビサ": ["IBIZA", "Ibiza"],
    "ディッパーダン サカエチカ店": ["Dipper Dan SakaeChika", "Dipper Dan"],
    "PLAZA〖11/7.open〗": ["PLAZA", "Plaza", "PLAZA 雜貨"],
    "CHARLES ＆ KEITH サカエチカ店〖7/20.オープン〗": ["CHARLES & KEITH", "Charles and Keith", "小CK"],
    "アシックスウォーキング名古屋サカエチカ": ["ASICS Walking Nagoya SakaeChika", "ASICS Walking", "ASICS", "亞瑟士", "亚瑟士"],
    "Ａｎｋｅｒ Ｓｔｏｒｅ サカエチカ": ["Anker Store SakaeChika", "Anker", "安克"],
    "＃C-pla": ["#C-pla", "C-pla", "Cpla", "扭蛋"],
    "ミスターミニット サカエチカ店": ["Mister Minit SakaeChika", "MISTER MINIT"],
    "atelier haruka / MANICURE HOUSE": ["atelier haruka", "MANICURE HOUSE"],
    "Ｄｒ.ｓｔｒｅｔｃｈ（ドクターストレッチ）　サカエチカ店": ["Dr.stretch SakaeChika", "Dr. Stretch", "Doctor Stretch"],
    "IQOSストア 名古屋": ["IQOS Store Nagoya", "IQOS"],
    "トラベレックス名古屋栄店": ["Travelex Nagoya Sakae", "Travelex", "通濟隆", "通济隆"],
    "なんぼや": ["Nanboya", "NANBOYA"],
    "ＶＩＴＡ": ["VITA"],
    "アエナ〖10/23.open〗": ["AENA", "Aena"],
    "Quark 名古屋栄店": ["Quark Nagoya Sakae", "Quark", "ROLEX", "Rolex", "勞力士", "劳力士"],
    "HISサカエチカ営業所": ["HIS SakaeChika", "HIS"],
    "ＯＷＮＤＡＹＳ": ["OWNDAYS", "Owndays", "OWNDAYS眼鏡"],
    "カスカード サカエチカ店": ["Cascade SakaeChika", "Cascade Bakery", "CASCADE"],
    "Apple 名古屋栄": ["Apple Nagoya Sakae", "Apple Store", "蘋果", "苹果"],
    "ドン・キホーテ 栄本店": ["Don Quijote Sakae Honten", "Donki", "DON DON DONKI", "唐吉訶德", "唐吉诃德"],
}

ENGLISH_PREFERRED = {
    "無印良品": "MUJI", "マツモトキヨシ": "Matsumoto Kiyoshi", "薬マツモトキヨシ": "Matsumoto Kiyoshi",
    "ザ・ダイソー":"DAISO", "ユニクロ":"UNIQLO", "ジーユー":"GU", "オニツカタイガー":"Onitsuka Tiger",
    "栄ロフト":"Sakae Loft", "成城石井":"Seijo Ishii", "テスラ名古屋栄":"Tesla Nagoya Sakae",
    "ブルーボトルコーヒー":"Blue Bottle Coffee", "ガーミンストア名古屋":"Garmin Store Nagoya",
    "金子眼鏡店":"Kaneko Optical", "中川政七商店":"Nakagawa Masashichi Shoten", "モンベル 名古屋栄店":"mont-bell",
    "ポケモンセンターナゴヤ":"Pokémon Center Nagoya", "ヨウジヤマモト":"Yohji Yamamoto",
    "ジブリがいっぱい どんぐり共和国":"Donguri Republic", "ハリー・ポッター　マホウドコロ":"Harry Potter Mahou Dokoro",
    "Cartier":"Cartier", "CHANEL":"CHANEL", "HERMÈS":"HERMÈS", "LOUIS VUITTON":"LOUIS VUITTON",
    "アークテリクス":"Arc'teryx", "炭焼 うな富士":"Unagi Fuji", "炭焼 うな富士 栄店":"Unagi Fuji Sakae",
    "スターバックス リザーブ® カフェ":"Starbucks Reserve Cafe",
    "Apple 名古屋栄":"Apple Nagoya Sakae", "ドン・キホーテ 栄本店":"Don Quijote Sakae Honten",
    "ドン・キホーテ 栄三丁目店":"Don Quijote Sakae 3-chome"
}
ZH_PREFERRED = {
    "無印良品":"無印良品", "マツモトキヨシ":"松本清", "薬マツモトキヨシ":"松本清",
    "ザ・ダイソー":"大創 DAISO", "ユニクロ":"UNIQLO 優衣庫", "ジーユー":"GU",
    "オニツカタイガー":"Onitsuka Tiger 鬼塚虎", "栄ロフト":"榮 LOFT", "成城石井":"成城石井",
    "テスラ名古屋栄":"Tesla 特斯拉", "ブルーボトルコーヒー":"Blue Bottle 藍瓶咖啡",
    "ガーミンストア名古屋":"Garmin 名古屋", "金子眼鏡店":"金子眼鏡", "中川政七商店":"中川政七商店",
    "モンベル 名古屋栄店":"mont-bell", "ポケモンセンターナゴヤ":"寶可夢中心名古屋",
    "ジブリがいっぱい どんぐり共和国":"吉卜力 橡子共和國", "ハリー・ポッター　マホウドコロ":"哈利波特 Mahou Dokoro",
    "Cartier":"Cartier 卡地亞", "CHANEL":"CHANEL 香奈兒", "HERMÈS":"HERMÈS 愛馬仕", "LOUIS VUITTON":"Louis Vuitton 路易威登",
    "アークテリクス":"Arc'teryx 始祖鳥", "炭焼 うな富士":"鰻富士", "炭焼 うな富士 栄店":"鰻富士 榮店",
    "スターバックス リザーブ® カフェ":"Starbucks Reserve 星巴克臻選",
    "Apple 名古屋栄":"Apple 名古屋榮", "ドン・キホーテ 栄本店":"唐吉訶德 榮本店",
    "ドン・キホーテ 栄三丁目店":"唐吉訶德 榮三丁目店"
}

def store(facility, floor, name, category="", zone="", extra_aliases=None, source_url=""):
    aliases = list(ALIASES.get(name, []))
    if extra_aliases:
        aliases.extend(extra_aliases)
    # Keep unique aliases while preserving order.
    seen=set(); aliases=[a for a in aliases if a and not (a.casefold() in seen or seen.add(a.casefold()))]
    en = ENGLISH_PREFERRED.get(name, romanize_ja(name))
    zh = ZH_PREFERRED.get(name, name)
    return {
        "facility": facility, "floor": floor, "zone": zone,
        "name_ja": name, "name_en": en, "name_zh": zh,
        "aliases": aliases, "category": category, "source_url": source_url,
        "verified": "2026-08-21"
    }

stores=[]
add=stores.append

# ---- Central Park (all underground/B1; official shop numbers are useful as zones) ----
central = [
("41","amepla","生活雜貨"),("45","Mon ange","服飾"),("96","鎌倉パスタ","餐飲"),("36","トルダス","服務"),
("71","AINZ＆TULPE","美妝"),("80","アエナ","美妝"),("17","WithGreen","食品"),("2","atelier haruka","美容"),
("10","リバイブ鍼灸接骨院","服務"),("44","イベントスペースbyマルイ","活動"),("97","丸亀製麺","餐飲"),("57","ケンタッキーフライドチキン","餐飲"),
("70","SMBC 三井住友銀行","金融"),("49","バイセル セントラルパーク2号店","服務"),("31","スガキヤ","餐飲"),("73","FASTGYM Lstyle","健身"),
("9","トヨタレンタカー","交通"),("19","ビアードパパの作りたて工房","甜點"),("34","わくわく広場","食品"),("46","OPEN HOUSE","服務"),
("37","Dream Capsule","扭蛋"),("40","Raise Me Up","服飾"),("47","テスラ　デリバリーセンター名古屋","汽車"),("53","旨し質よし にくよし","食品"),
("83","酒や おおたけ","食品"),("68","ラ フローレンス","配件"),("24","鶏五味","餐飲"),("56","下の一色 魚市場","食品"),
("6","茶香・丸源","食品"),("88","PARTS CLUB","飾品"),("72","ほけんの窓口","服務"),("60","スターバックス","咖啡"),
("65","gashacoco","扭蛋"),("27","てんぷら 松月","餐飲"),("52","BAKERY 京都桂別邸","烘焙"),("8","北海道うまいもの館","食品"),
("55","成城石井","超市"),("54","カネ井青果","食品"),("59","Cheeseとはちみつ","餐飲"),("18","デリカキッチン","熟食"),
("20","ミスタードーナツ","甜點"),("14","くまざわ書店","書店"),("66","Laundry","服飾"),("35","ITS’DEMO","雜貨"),
("75","SUIT SELECT","服飾"),("42","キクチ","眼鏡"),("51","VITA","美妝"),("82","decor","生活雜貨"),
("15","TULLY’S COFFEE","咖啡"),("25","すき家","餐飲"),("30","信州そば処 そじ坊","餐飲"),("84","OSLO COFFEE","咖啡"),
("33","ZETTERIA","餐飲"),("62","コメダ珈琲店","咖啡"),("32","自家製麺 杵屋","餐飲"),("29","牛たん焼き 仙台 辺見","餐飲"),
("28","どんぶり専門店 丼丼亭","餐飲"),("23","セブン-イレブン","便利商店"),("50","おしゃれ工房","修繕"),("1","MISTER MINIT","修繕"),
("12","infirmiere","生活雜貨"),("36","センパエポスカードセンター","服務"),("22","バイセル","服務"),("7","わしたショップ","食品"),
("13","KoKuMiN","藥妝"),("16","Jupiter","食品"),("21","ELECOM","3C"),("11","キャンドゥ","百元雜貨"),
("94","ラフィネ/無重力マッサージ","按摩"),("3","カラダファクトリー","按摩"),("5","Dr.ストレッチ","伸展"),("69","sucre sel","配件"),
("77","RANDA","鞋包"),("64","かばん屋こむ","鞋包"),("91","VAN","服飾"),("79","Té chichi / Lugnoncure","服飾"),
("78","Stola.","服飾"),("43","SM2","服飾"),("86","ROPÉ PICNIC","服飾"),("39","PuPille","服飾"),
("85","poolstudio vivier","服飾"),("89","9＆CO.","服飾"),("87","＆.NOSTALGIA","服飾"),("63","MICHEL KLEIN","服飾"),
("67","La Mare","服飾"),("4","ゴー！ゴー！古着","古著"),("93","GINZA Global Style","服飾"),("90","clear","服飾"),
("81","armoire caprice","服飾")]
for no,name,cat in central: add(store("central-park","B1F",name,cat, f"店號 {no}", source_url="https://www.centralpark.co.jp/search_kana/"))

# ---- SakaeChika current official floor map (2026-08-21; remodeling slots omitted) ----
# Store numbers are retained in `zone`, so adjacent duplicate shops (e.g. #C-pla) remain distinguishable.
sakaechika = [
("1","ムラサキヤ","美妝","北通路"),("2","にぎりたて サカエチカ店","食品","北通路"),("3","とんかつ新宿さぼてん","餐飲","北通路"),
("4","牛たん焼き 仙台辺見","餐飲","北通路"),("5","蕎麦いまゐ サカエチカ店","餐飲","北通路"),("6","タリーズコーヒー サカエチカ店","咖啡","北通路"),
("7","妙香園","茶葉","北通路"),("8","妙香園 MYOKOEN TEA STORE","茶飲／茶葉","北通路"),("9","ヱビスバー サカエチカ店","餐飲／酒吧","北通路"),
("10","すき家","餐飲","北通路"),("11","卵と私 栄店","餐飲","北通路"),("12","サンドイッチハウス メルヘン","食品","北通路"),
("13","ドトールコーヒーショップ","咖啡","北通路"),("14","セブン銀行ATMコーナー","ATM","店號14"),("15","えびのや サカエチカ店","餐飲","北通路"),
("16","カルディコーヒーファーム","食品／咖啡","北通路"),("17","だし茶漬け+肉うどん えん 名古屋サカエチカ店","餐飲","北通路"),
("18","東鮓本店 サカエチカ店","壽司","北通路"),("19","鶏三和","餐飲","北通路"),("20","リンツ ショコラ ブティック","甜點","北通路"),
("21","d garden 名古屋栄店","電信","大同特殊鋼 Phenix Square"),("22","ドコモ iPhone/ iPadリペアコーナー","手機維修","大同特殊鋼 Phenix Square"),
("23","アマノ サカエチカ店","藥妝","東通路"),("24","調剤薬局アマノ","藥局","東通路"),("25","オリンピア","生活雜貨","東通路"),
("26","オリンピア","生活雜貨","東通路"),("27","星乃珈琲店","咖啡","東通路"),("28","ゴンチャ サカエチカ店","飲料","東通路"),
("29","cassetto","服飾／雜貨","店號29"),("30","大和屋守口漬総本家","食品","東通路"),("31","絹屋サカエチカ店","服飾／雜貨","東通路"),
("32","Cupping Room @ caffe bontain サカエチカ店","咖啡","東通路"),("33","tutuanna GRANDE","服飾","東通路"),("34","マドラス 栄地下店","鞋類","東通路"),
("35","madras REPAIR","鞋類維修","東通路"),("36","眼鏡市場 サカエチカ店","眼鏡","東通路"),("37","hb(エイチ・ビー)","服飾","東通路"),
("38","prime donna","服飾","東通路"),("39","モンテーヌ サカエチカ","珠寶／鐘錶","東通路"),("40","ＪＩＮＳ","眼鏡","東通路"),
("41","Lattice","飾品／雜貨","東通路"),("42","SUD et NORD","服飾","東通路"),("43","イビサ","鞋包","東通路"),
("44","ディッパーダン サカエチカ店","甜點","店號44"),("45","PLAZA〖11/7.open〗","生活雜貨","西通路"),
("46","CHARLES ＆ KEITH サカエチカ店〖7/20.オープン〗","鞋包","西通路"),("47","アシックスウォーキング名古屋サカエチカ","鞋類","西通路"),
("48","Ａｎｋｅｒ Ｓｔｏｒｅ サカエチカ","3C","西通路"),("49","＃C-pla","扭蛋","西通路"),("50","＃C-pla","扭蛋","西通路"),
("51","ミスターミニット サカエチカ店","修繕","西通路"),("52","atelier haruka / MANICURE HOUSE","美容","西通路"),
("54","Ｄｒ.ｓｔｒｅｔｃｈ（ドクターストレッチ）　サカエチカ店","伸展","西通路"),("55","IQOSストア 名古屋","服務","西通路"),
("57","すずらん鍼灸接骨院 サカエチカ院","服務","西通路"),("58","ほけんの窓口 サカエチカ店","服務","西通路"),
("61","ウィッグ　ユキ","假髮","西通路"),("62","まさるスタンド328 by GreenOcean","手作／雜貨","西通路"),("63","SCHOOL UNIFORM ITO","服飾","西通路"),
("64","トラベレックス名古屋栄店","外幣兌換","西通路"),("65","ヴェラモーレ ディ ヌークレオ名古屋本店","珠寶","西通路"),
("66","なんぼや","精品收購","西通路"),("67","ＶＩＴＡ","美妝","西通路"),("68","アエナ〖10/23.open〗","美妝／生活雜貨","西通路"),
("69","カメラのキタムラ","相機","西通路"),("70","Quark 名古屋栄店","鐘錶","西通路"),("71","HISサカエチカ営業所","旅行服務","西通路"),
("72","ＯＷＮＤＡＹＳ","眼鏡","西通路"),("73","カスカード サカエチカ店","烘焙","西通路"),
]
for no,name,cat,zone in sakaechika:
    add(store("sakaechika","地下街",name,cat,f"{zone}／店號 {no}",source_url="https://sakaechika.com/floor-map/"))

# ---- Mori no Chikagai ----
mori = [
("北一番街","セブン-イレブン名古屋栄森の地下街","便利商店"),("北一番街","ポジティブストレッチ 森の地下街店","伸展"),
("北一番街","ナチュラルボディ(1号店)","按摩"),("北一番街","tutuanna","服飾"),("北一番街","先斗入ル","餐飲"),
("北一番街","想吃担担面","餐飲"),("北一番街","フット・セラピー","按摩"),("北二番街","ギャラリーチカシン","藝廊"),
("北二番街","栄サービスセンター","服務"),("北二番街","ユキオスタンプ","收藏"),
("中央一番街","チカシン 中央一番街店","飲料"),("中央一番街","お酒の美術館 栄森の地下街店","酒吧"),
("中央一番街","ruinas 栄森の地下街店","飾品"),("中央一番街","ReSARTO 名古屋栄店","服飾"),("中央一番街","あーる工房","修繕"),
("中央一番街","廣寿司","餐飲"),("中央一番街","ファスト整体スタンドCHARGE","按摩"),("中央一番街","CAFE de CRIE","咖啡"),
("中央一番街","カメラのアマノ","相機"),("中央一番街","アマノドラッグ","藥妝"),("中央一番街","粥餐庁","餐飲"),
("中央一番街","KANEYA fruit works","水果"),("中央一番街","楽天モバイル","電信"),("中央一番街","miculi","服飾"),
("中央一番街","Mr.BOB","服飾"),("中央一番街","KOMEHYO 買取センター","精品收購"),
("南一番街","コンパル","咖啡"),("南一番街","麺処 彩和","餐飲"),("南一番街","SWEETS BOX","甜點"),
("南一番街","tamy","服飾"),("南一番街","堀田商事","服飾"),("南一番街","KAJIURA","服飾"),
("南一番街","えびせん〇","食品"),("南一番街","credo","服飾"),("南一番街","名駅チケット","票券"),
("南一番街","Eis","甜點"),("南一番街","地雷也","食品"),("南一番街","酒津屋","餐飲"),
("南一番街","おにまる","飯糰"),("南一番街","スギヤマ薬品","藥妝"),("南一番街","Heart Flower","花店"),
("南一番街","Shoes & Repair SEVEN","鞋類"),("南一番街","innocence","飾品"),("南一番街","madras","鞋類"),
("南二番街","パリミキ","眼鏡"),("南二番街","ビアードパパ","甜點"),("南二番街","鈴波","食品"),
("南二番街","VIE DE FRANCE","烘焙"),("南二番街","Airystep","鞋類"),("南二番街","フォンテーヌ","假髮"),
("南二番街","LIBE","服飾"),("南二番街","QB HOUSE","理髮"),("南二番街","SALON de Medicell","美容"),
("南三番街","PHYLO","服飾"),("南三番街","PET PARADISE","寵物"),("南三番街","Yoajung Sakae","甜點"),
("南三番街","BRICK HOUSE","服飾"),("南三番街","スギヤマ栄東店","藥妝"),("南三番街","ナチュラルボディ(2号店)","按摩"),
("南四番街","MAKINO","服飾"),("南四番街","enamu","服飾"),("南四番街","アエナ","美妝"),("南四番街","ラフィネ","按摩"),
("南四番街","UR","服務"),("南四番街","Orange Heart","生活雜貨"),("南四番街","プレイガイド","票券")]
for zone,name,cat in mori: add(store("mori-chikagai","B1F",name,cat,zone,source_url="https://www.chikashin.com/town/sakae.html"))

# ---- Oasis 21 (Galaxy Plaza / B1-like shopping floor) ----
oasis = [
("アレックスコンフォート","生活雜貨"),("ガチャガチャの森","扭蛋"),("ガールズミニョン","拍貼"),("GIFTS PREMIUM","食品"),
("ザ・ダイソー","百元雜貨"),("セブン-イレブン","便利商店"),("ドラゴンズストア サカエ","主題商店"),("ジブリがいっぱい どんぐり共和国","角色商品"),
("初恋♡生活 WAKASA＆Co.Books","書店"),("ハニーズ","服飾"),("ハリー・ポッター　マホウドコロ","角色商品"),("ピピッと！あいち","食品"),
("薬マツモトキヨシ","藥妝"),("廻転寿司 にぎりの徳兵衛","餐飲"),("かき氷屋 川久","甜點"),("カフェ・ド・クリエ","咖啡"),
("カフェ ヴィゴーレ","咖啡"),("倉式珈琲店","咖啡"),("ゴンチャ","飲料"),("サーティワン アイスクリーム","甜點"),
("上海湯包小館","餐飲"),("ジェリコ堂byKOMEDA","咖啡"),("Joy China 信忠閣","餐飲"),("鈴の屋","餐飲"),
("スターバックス コーヒー","咖啡"),("デリカキッチン","熟食"),("とんかつ新宿さぼてん","餐飲"),("Heart Bread ANTIQUE / Pastel","烘焙"),("マクドナルド","速食")]
for name,cat in oasis: add(store("oasis21","B1F／Galaxy Plaza",name,cat,"",source_url="https://www.sakaepark.co.jp/shops/"))

# ---- Maruei Galleria ----
maruei = {
"1F":[("UPTOWN やまびこ","餐飲"),("Aesop","美妝"),("インスパイラル","眼鏡"),("ウタマスパイス","美妝"),("GRANY","食品"),("G-SHOCK STORE NAGOYA","鐘錶"),("SUITSQUARE","服飾"),("スシロー","壽司"),("成城石井","超市"),("テスラ名古屋栄","汽車"),("PAPABUBBLE","糖果"),("Phi cream ＆ croissant","咖啡"),("麺処 ぐり虎","拉麵"),("Yoajung","甜點")],
"2F":[("無印良品","生活雜貨")],
"3F":[("ウォンシャタウン","韓國商品"),("ウォンシャチキンプレミアム","餐飲"),("鰻のノリスケ","鰻魚"),("お酒の美術館","酒吧"),("おたる政寿司","壽司"),("釜炊きごはんとハンバーグ タイチ食堂","餐飲"),("GALETTES CAFÉ RHUBARBE BAR À CIDRE","咖啡"),("ウクライナ料理レストラン ジート","餐飲"),("叙々苑","燒肉"),("FIT-EASY","健身"),("TSUKUMO食堂","餐飲"),("凄いTKGたまらん / 大衆酒場ミチシルベ","餐飲"),("pasta家","義大利麵")]
}
for fl,items in maruei.items():
    for name,cat in items: add(store("maruei-galleria",fl,name,cat,"",source_url="https://maruei-galleria.jp/?post_type=shop&s="))

# ---- SKYLE / MELSA / SAKAE NOVA ----
skyle = {
"9F":["サプナ","コモ","お台所ふらり","カレーのあさくま 栄スカイル店","川次","麺家 神明","CREPE DE GIRAFE","タワーレコードカフェ","イシバシ楽器","イシバシミュージックレゾン名古屋","占い稲葉匡哉"],
"8F":["ブックオフスーパーバザー"], "7F":["ダイソー、スリーピー、スタンダードプロダクツ"],
"6F":["ジーユー","N+","メガネスーパー","ABC-MART","ユザワヤ"], "5F":["ユニクロ"],
"4F MELSA":["3COINS+plus","L.L.Bean","r・p・s","iPhone修理救急便","M.wish Avance","栄あおば接骨院はりきゅう院","ビューティー アイラッシュ","ウエディングマルシェ","gashacoco","なんぼや","A・C SeLection"],
"B1F":["洋麺屋五右衛門","四代目 一八 メルサ栄御殿","さが美","ミストコイル","SUBWAY","ラフィネ","バロックリペアワークス","カフェ・ド・クリエ"],
"B2F":["ニトリEXPRESS","toreta","マツモトキヨシ","そじ坊","占いコレクト"],
"SAKAE NOVA 8F":["ヴァン・モア","佛蘭西館"], "SAKAE NOVA 7F":["ヒューマンアカデミー栄校","ゆう工房 名古屋栄教室","佐藤貴美枝ニットソーイングクラブ","ファインアート オフィス七瀧","メタモルフォーゼ","Na＋H"],
"SAKAE NOVA 6F":["栄ロフト"], "SAKAE NOVA 5F":["栄ロフト"], "SAKAE NOVA 4F":["栄ロフト"], "SAKAE NOVA 3F":["栄ロフト"],
"SAKAE NOVA 2F":["ROQUE","ORIHICA POPUP","DOUX SAC’S","Zoff"], "SAKAE NOVA 1F":["楽天モバイル","オニツカタイガー"], "SAKAE NOVA B1F":["HMV"]
}
for fl,names in skyle.items():
    for name in names: add(store("skyle-nova-melsa",fl,name,"", "", source_url="https://skyle.jp/floor/"))

# ---- LACHIC known brand data ----
lachic = {
"1F":["Dolce & Gabbana","Burberry","Comme des Garçons","kolor","Marni","Café Ladurée","Maison Margiela Fragrances","Ron Herman","Il Bisonte","Chrome Hearts","MM6 Maison Margiela","BLACK COMME des GARÇONS","John Masters Organics"],
"2F":["BEAMS","Deuxième Classe","UNITED ARROWS"],
"3F":["ティアラ","バンヤードストーム","ドレステリア","アルアバイル","シップス","プラージュ","アトリエ スピック＆スパン","トゥモローランド","ロクシタン"],
"4F":["アンフィ","フリースピリッツ","プチバトー","スポーツクエスト","ヤヌーク","ピー・オー・ティー・アール","ビショップ","カンペール","ユナイテッドアローズ グリーンレーベル リラクシング","ナノ・ユニバース","タビオ","アー・ペー・セー","マリメッコ","マークスアンドウェブ","クレドラン","ジュエッテ","イー・エム","コレット ギフト","オーバーライド","アネモネ"],
"5F":["クラシコ","ブリーフィング","ジャーナルスタンダードファニチャー","ソラ","ヘリーハンセン","ニュートラルワークス.","ザ・ノース・フェイス","カンタベリー","キーン ガラージ","アンドワンダー"],
"B1F":["アフタヌーンティー・ティールーム","アフタヌーンティー・リビング","ピエーノ","エンハーブ","ナチュラル 美容ドリンク専門店 エルビタ","バースデイ・バー＆キッチン","スープ ストック トーキョー","ウィズグリーン","アコメヤ トウキョウ"]
}
for fl,names in lachic.items():
    for name in names: add(store("lachic",fl,name,"", "", source_url="https://www.lachic.jp/floor/"))

# ---- HAERA (2026-06-11 opened; official 65-shop lineup) ----
# Official opening release lists 65 shops across B2F–4F; some luxury flagships span multiple levels.
haera = {
"B1F～3F":["HERMÈS","LOUIS VUITTON"],
"1F～2F":["Cartier"],
"1F～3F":["CHANEL"],
"1F":["スキマ","NONFICTION","BYREDO","FUEGUIA 1833","DIPTYQUE"],
"2F":["アークテリクス","DESCENTE","Snow Peak"],
"3F":["MIDWEST","AAPE STORE","SAVE THE DUCK","ECCO","agnès b.","COS","RINKAN","フォーナインズ","GANZO","Clarks Originals","SMYTHSON","Macqlo"],
"4F":["BRIANZA NAGOYA","炭焼 うな富士 栄店","MACAON Pintxos y Arroces","YORONIKU NAGOYA","和牛スギモト 燦","月島もんじゃ タマトヤ","築地すしくろ"],
"B2F":["Sta.","ERICK SOUTH","スターバックス リザーブ® カフェ","SOLO PIZZA Napoletana da Luigi SAKAE","天ぷらの浜金 ～旨い魚と揚げたて天ぷら～","スナック・ピラーズ","KOUGEI","博多もつ鍋おおやま","麺と前 たかさご","とんかつ わだ福","廻転鮨 銀座おのでら","立呑 引手数多","ポーたま","焼肉ステーキ弁当セジョン×海苔弁いちのや","焼鳥 とりこころ","Café/Bistro Parisien Le Beurre Noisette","名古屋コーチン鶏おでん 清水","立ち食い寿司 極"],
"B1F":["坪井花苑","LOUANGE TOKYO Le Château","PIERRE MARCOLINI","紅茶専門店TEAPOND","L’ABEILLE","パティスリー GIN NO MORI Ludique","La Maison du R NAGOYA","National Bakery","memento mori","赤坂おぎ乃和甘","丸山珈琲","Yonemura the Store","Mr. CHEESECAKE","CARAMEL CAMEL","ゆえん","BON ALLURE"]
}
for fl,names in haera.items():
    for name in names: add(store("haera",fl,name,"", "", source_url="https://haera.parco.jp/floor/"))

# ---- Nagoya Sakae Mitsukoshi international boutiques / key departments ----
mitsu = {
"1F":["Tiffany & Co.","Patek Philippe","Boucheron","Berluti","Loewe"],
"2F":["Akris","Chloé","Comme des Garçons Comme des Garçons","The Row","Saint Laurent","Giorgio Armani","Jil Sander","Stella McCartney","Stone Island","Celine","Sergio Rossi","Tom Ford","Thom Browne","Balenciaga","Foxey","Bottega Veneta","Maison Margiela"]
}
for fl,names in mitsu.items():
    for name in names: add(store("mitsukoshi",fl,name,"精品", "", source_url="https://www.mitsukoshi.mistore.jp/nagoya/shop_search.html"))

# ---- Matsuzakaya key brands; 2026 floor guide/brand lineup ----
matsu = {
"本館 3F":["Ami Paris","alexanderwang","Emporio Armani","Jil Sander","KENZO","LEMAIRE","Maison Margiela","MANOLO BLAHNIK","MARNI","PRADA","PUCCI","Rick Owens","sacai","JIMMY CHOO"],
"本館 4F":["ADORE","ANAYI LA PLACE","BEIGE,","BLANC IRIS","BONAVENTURA"]
}
for fl,names in matsu.items():
    for name in names: add(store("matsuzakaya",fl,name,"精品／服飾", "", source_url="https://www.matsuzakaya.co.jp/nagoya/floor/"))

# ---- PARCO key floor anchors and common destinations ----
parco = {
"東館 B1F":["トイズキング","プリキュア プリティストア","まじかるちいかわストア","むにゅぐるみパティオ","mofusand もふもふストア@名古屋PARCO"],
"東館 1F":["TORCH TORCH"],
"東館 2F":["ポケモンセンターナゴヤ"],
"東館 3F":["KIRBY’S PUPUPU MARKET","KIDDY LAND","コウペンちゃんのおみせやさん","スヌーピータウンショップ","すみっコぐらしSHOP","Sailor Moon store -petite-","ちいかわらんど","miffy style","リラックマストア"],
"東館 4F":["アニメイト","#C-pla"],
"東館 6F":["タワーレコード"],
"西館 B1F":["Gong cha","ちいかわ焼き","SUBWAY","ファンタジー ヴィレッジ"],
"西館 1F":["HARBS","MEDICOM TOY PLUS NAGOYA"],
"西館 7F":["極味や","金沢まいもん寿司","ちいかわラーメン 豚"],
"西館 8F（2026/9/4 OPEN）":["ゴジラ・ストアNagoya","仮面ライダーストア名古屋","クレヨンしんちゃんオフィシャルショップ アクションデパート名古屋店","AniBirth","にしむらゆうじ購買部本店名古屋","シルバニアファミリー森のお家Premium","ONE PIECE 麦わらストア名古屋店","THE GUEST CAFE BY PARCO","スイーツパラダイス／コラボパラダイス","PARCO HALL"],
"南館 B1F":["BAYCREW'S STORE"], "南館 1F":["BAYCREW'S STORE"], "南館 2F":["BAYCREW'S STORE"], "南館 3F":["BAYCREW'S STORE"],
"南館 6F":["島村楽器"], "midi 1F":["ヨウジヤマモト","Eggs 'n Things"]
}
for fl,names in parco.items():
    for name in names: add(store("parco",fl,name,"", "", source_url="https://nagoya.parco.jp/floor/"))

# ---- Chunichi Building complete B1/1F/2F + selected 3F ----
ch_b1=["マツモトキヨシ 中日ビル店","DE CARNERO CASTE NAGOYA","TOIRO","クロプリ名古屋","ヴィノスやまざき","YORKYS Creperie / PIECE OF BAKE","わくわく広場","丸明 中日ビル店","來杏 China厨房","デリー プラナーリ","SMART男前鮓","マルチューラーメン","ユウゼン","Mega Kebab 中日ビル店","天婦羅きしめん たもん","おにぎりのありんこ 中日ビル店","YATAGARASU","ファミリーマート 中日ビル店"]
ch_1=["ブルーボトルコーヒー","おかしな大地 from farm to spoon by Enakawakamiya","ガーミンストア名古屋","HOKA","モルトンブラウン 中日ビル店","RED WING SHOE STORE NAGOYA CHUNICHI BLDG","Paraboot名古屋栄店","Rust Sakae","HARUTA 中日ビル店","アトリエ ニキティキ 中日ビル店","potec","S.C.N.T（セント）","10mois SAKAE","金子眼鏡店","sot rooms","TWG Tea 名古屋栄","中川政七商店","MONOLITH NAGOYA"]
ch_2=["モンベル 名古屋栄店","COOK&DINE HAYAMA 名古屋中日ビル店","SAKAeL MARCHE","フェイスレコード 名古屋","薫玉堂 名古屋中日ビル店","器まるかく","文喫 栄","喫茶 セントラルサニー","TERAKADO COFFEE","免税カウンター"]
ch_3=["FURUSHO","Gaba","LA BODEGA","うなぎ兼光","LIANHUA","焼肉丸明","博多天ぷら たかお","すぱじろう"]
for fl,names in [("B1F",ch_b1),("1F",ch_1),("2F",ch_2),("3F",ch_3)]:
    for name in names: add(store("chunichi-building",fl,name,"", "", source_url=f"https://chunichi-building.jp/shop/floor/{'b1' if fl=='B1F' else fl.lower()}/"))

# ---- Sunshine Sakae ----
sun = {"B1F":["Grand Canyon Plaza"],"1F":["ヨドバシカメラ サンシャインサカエ店","ダイコクドラッグ"],"2F":["Sky-Boat"],"上層階":["ひだまりこころクリニック","おひさま薬局","ONE’s NAGOYA VILA"]}
for fl,names in sun.items():
    for name in names: add(store("sunshine-sakae",fl,name,"", "", source_url="https://www.sunshine-sakae.jp/floor/index.html"))

# ---- Nagoya ZERO GATE (official floor guide; JUMP SHOP is 1F) ----
zero_gate={
"1F":["チャールズ＆キース","ジャンプショップ名古屋店","リーバイス®ストア","gashacoco"],
"2F":["BANANA REPUBLIC","TCB 東京中央美容外科","Yogibo Store"],
"3F":["ゴルフパートナー × ヴィクトリアゴルフ 名古屋栄店"]
}
for fl,names in zero_gate.items():
    for name in names: add(store("zero-gate",fl,name,"", "", source_url="https://zerogate.parco.jp/nagoya/"))

# ---- standalone ----
add(store("apple-sakae","路面店","Apple 名古屋栄","3C", source_url="https://www.apple.com/jp/retail/nagoyasakae/"))
add(store("donki-sakae","路面店","ドン・キホーテ 栄本店","量販／藥妝", source_url="https://www.donki.com/store/shop_detail.php?shop_id=240"))
add(store("donki-sakae-3chome","路面店","ドン・キホーテ 栄三丁目店","量販／藥妝", source_url="https://www.donki.com/"))

# make ids and dedupe exact facility/floor/zone/name.
# Zone is included because some underground streets have two adjacent branches of the same shop.
out=[]; seen=set(); used_ids={}
for s in stores:
    key=(s['facility'], s['floor'], s.get('zone',''), unicodedata.normalize('NFKC', s['name_ja']).casefold())
    if key in seen: continue
    seen.add(key)
    slug=re.sub(r'[^a-z0-9]+','-', unicodedata.normalize('NFKC', s['name_en'] or s['name_ja']).lower()).strip('-')
    base=f"{s['facility']}-{slug or len(out)+1}"
    used_ids[base]=used_ids.get(base,0)+1
    s['id']=base if used_ids[base]==1 else f"{base}-{used_ids[base]}"
    out.append(s)

if __name__ == "__main__":
    (ROOT/'data'/'stores.seed.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    (ROOT/'data'/'stores.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f"wrote {len(out)} stores")
