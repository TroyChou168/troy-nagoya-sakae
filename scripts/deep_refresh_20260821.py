#!/usr/bin/env python3
import json,re,unicodedata
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'
TODAY='2026-08-21'

try:
    from pykakasi import kakasi
    KAKASI=kakasi()
except Exception:
    KAKASI=None

# Read alias dictionaries from build_seed.py without importing it (the file is a generator and writes data on import).
import ast
ALIASES={}; ENGLISH_PREFERRED={}; ZH_PREFERRED={}
try:
    tree=ast.parse((ROOT/'scripts'/'build_seed.py').read_text(encoding='utf-8'))
    wanted={'ALIASES','ENGLISH_PREFERRED','ZH_PREFERRED'}
    for node in tree.body:
        if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name) and node.targets[0].id in wanted:
            globals()[node.targets[0].id]=ast.literal_eval(node.value)
except Exception:
    pass

def clean(x): return re.sub(r'\s+',' ',unicodedata.normalize('NFKC',str(x or ''))).strip()
def nk(x): return re.sub(r'[^0-9a-zぁ-んァ-ヶ一-龯]+','',clean(x).casefold())
def romanize(x):
    if not x or re.search(r'[A-Za-z]',x) or not KAKASI: return x if x and re.search(r'[A-Za-z]',x) else ''
    try: return ' '.join(i['hepburn'] for i in KAKASI.convert(x)).strip()
    except Exception: return ''

def parse_names(text):
    return [clean(x) for x in text.split('|') if clean(x)]

def record(fac,floor,name,source,zone='',category='',aliases=None):
    preferred_en=ENGLISH_PREFERRED.get(name,'')
    preferred_zh=ZH_PREFERRED.get(name,'')
    latinish=bool(re.search(r'[A-Za-z]',name))
    a=list(dict.fromkeys((aliases or []) + ALIASES.get(name,[])))
    return {
        'facility':fac,'floor':floor,'zone':zone,
        'name_ja':name,
        'name_en':preferred_en or (name if latinish else romanize(name)),
        'name_zh':preferred_zh or name,
        'aliases':a,'category':category,'source_url':source,'verified':TODAY
    }

def add_group(arr,fac,floor,text,source,zone='',category=''):
    for n in parse_names(text): arr.append(record(fac,floor,n,source,zone,category))

# --- Nagoya PARCO: official floor pages, refreshed 2026-08-21 ---
PARCO='https://nagoya.parco.jp/floor/'
cur=[]
parco_groups={
('西館 B1F','https://nagoya.parco.jp/floor/detail/?f=b1f&ft=type2','餐飲／生活'):
'''サンマルクカフェ|CHUO CONTACT / Measis|fantasy village|My fave|amano|LUNA EARTH|SALAD BOWL|Gong cha|BAGEL & BAGEL|ステラおばさんのクッキー|シルバニアファミリー森のお家 Premium|SUBWAY|ちいかわ焼き|Matoeru|MARY QUANT|LeSportsac|LUSH|ROSEMARY|ポムダムールトーキョー''',
('西館 1F','https://nagoya.parco.jp/floor/detail/?f=1f&ft=type2','服飾／美妝'):
'''DIESEL|JUSTIN DAVIS|SeaRoomlynn|Matin Kim|UGG®|Officine Universelle Buly|CosmeKitchen|Biople|STAR JEWELRY|4℃|SABON|gelato pique|MEDICOM TOY PLUS NAGOYA|HARBS|NUBIAN|BlackEyePatch|Samantha Thavasa Petit Choice|MARITHÉ FRANÇOIS GIRBAUD|AUX PARADIS|atmos|Q.O.L.COFFEE BREWERS|STUDIOUS|Ground Y|Vivienne Westwood RED LABEL|岡本造花店|タバコショップ|インフォメーション|外貨両替機|防災センター''',
('西館 2F','https://nagoya.parco.jp/floor/detail/?f=2f&ft=type2','服飾'):
'''POKER FACE|SNKRDUNK|Calvin Klein|Dr. Martens|RIVE DROITE|SNIDEL|Clarks|Mila Owen|PAMM|PUBLIC TOKYO|LILY BROWN|Arpege story|DIANA|ONWARD CROSSET Select|SNIDEL HOME|Lui's/EX/store|STUDIOUS WOMENS|UNITED TOKYO|FREAK'S STORE''',
('西館 3F','https://nagoya.parco.jp/floor/detail/?f=3f&ft=type2','服飾'):
'''BABY,THE STARS SHINE BRIGHT／ALICE and the PIRATES|AIMER|WACOAL The Store|AnMILLE|THE KISS +|OSMOSIS|misch masch|JILL by JILL STUART|And Couture|Dorry Doll|Darich|ROYAL PARTY|rienda|貴和製作所|PROPORTION|KINO THE KEI|KBF|REDYAZEL|GRVR|ammicco|Ungrid|WILLSELECTION|MERCURYDUO|HARE LADIES|San-ai Resort|MILKFED.|ANNA SUI|PEACH JOHN''',
('西館 4F','https://nagoya.parco.jp/floor/detail/?f=4f&ft=type2','服飾'):
'''RESEXXY|RETRO GIRL|RISA MAGLI|OLIVE des OLIVE|PAGEBOY|EVRIS|evelyn|GYDA|Ciara|RAY CASSIN|LOWRYS FARM|ORiental TRaffic|Heather|SLY|EMODA|nmtc+|MUCENT|MURUA|SELVE|LAGUA GEM|jóuetie|merry jenny|N°3 NICE CLAUP|dazzlin|furifu|Chico|MOUSSY|DHOLIC|Candy Stripper|EATME|CREE'MARE by DHOLIC|HTH|RNA MEDIA|AMPHI|SpRay / Libby&Rose|RAVIJOUR|JEANASiS|F i.n.t|LIZ LISA|w closet|RANDA|PARCOカードカウンター''',
('西館 5F','https://nagoya.parco.jp/floor/detail/?f=5f&ft=type2','服飾'):
'''NO ID.|FABRIC TOKYO|MONSIEUR NICOLE canal deux|MWT GARAGE|NICOLE CLUB FOR MEN|1PIU1UGUALE3|Dickies|Tranzition by pazzo|LHP|FRED PERRY|KIKUCHI|BEAVER|ABAHOUSE|HIGH STREET/DA-NAvie|Vivienne Westwood MAN|Timberland|ROYAL FLASH|LÝFT|BLESS Ü|OneStyle|agnès b.HOMME|B'2nd|印|AWESOME VINTAGE ＆ ONE STYLE CLOTHING STORE|GREGORY|MSPC PRODUCT sort''',
('西館 6F','https://nagoya.parco.jp/floor/detail/?f=6f&ft=type2','服飾／服務'):
'''ABC-MART GRAND STAGE|COLLECTORS|HARE|RAGEBLUE|code:graphy|Chikashitsu +|My Sugar Babe / Beck and call|Younger Song / CENTIMETER|OLD ORDER|HUF|Lee|A'GEM/9|Zoff|千賀デンタルクリニック|矢場町眼科''',
('西館 7F','https://nagoya.parco.jp/floor/detail/?f=7f&ft=type2','餐飲'):
'''STARBUCKS COFFEE|金沢まいもん寿司|東京上野焼肉 陽山道|Yummy Hawaiian BBQ|ちいかわラーメン 豚|CHEESE＆DORIA.sweets|コリアンキッチン シジャン|とんかつ和幸|ロンフーダイニング|chano-ma|ローストビーフYOSHIMI|ウォンシャチキン プレミアム|札幌スープカリー SUGOMI|極味や''',
('東館 B1F','https://nagoya.parco.jp/floor/detail/?f=b1f&ft=type1','角色／活動'):
'''トイズキング|PARCO BOX|むにゅぐるみパティオ|プリキュア プリティストア 名古屋店|まじかるちいかわストア|mofusand もふもふストア＠名古屋PARCO|クレヨンしんちゃんPOP UP SHOP''',
('東館 1F','https://nagoya.parco.jp/floor/detail/?f=1f&ft=type1','服飾'):
'''伊神切手社|Cotopaxi|Kodak Apparel|La SESSIONS|crocs|MIZUNO SHOP|TORCH TORCH|THE CAP''',
('東館 2F','https://nagoya.parco.jp/floor/detail/?f=2f&ft=type1','角色／動漫'):'Pokémon Center NAGOYA',
('東館 3F','https://nagoya.parco.jp/floor/detail/?f=3f&ft=type1','角色／動漫'):
'''ちいかわらんど|コウペンちゃんのおみせやさん|miffy style|スヌーピータウンショップ|すみっコぐらしSHOP|リラックマストア|KIRBY’S PUPUPU MARKET|KIDDY LAND|Sailor Moon store -petite-''',
('東館 4F','https://nagoya.parco.jp/floor/detail/?f=4f&ft=type1','角色／動漫'):'#C-pla|アニメイト',
('東館 5F','https://nagoya.parco.jp/floor/detail/?f=5f&ft=type1','寵物'):'矢場動物堂 PRODUCED BY ONELOVE',
('東館 6F','https://nagoya.parco.jp/floor/detail/?f=6f&ft=type1','音樂／服務'):'タワーレコード|avex Youth studio NAGOYA',
('東館 7F','https://nagoya.parco.jp/floor/detail/?f=7f&ft=type1','服務／鐘錶'):'コミュファeスポーツスタジアム NAGOYA|A.M.I',
('東館 8F','https://nagoya.parco.jp/floor/detail/?f=8f&ft=type1','娛樂'):'センチュリーシネマ|クラブクアトロ',
('midi 1F','https://nagoya.parco.jp/floor/detail/?f=1f&ft=type4','服飾／餐飲'):"LIMI feu|ヨウジヤマモト|Eggs 'n Things",
('midi 3F','https://nagoya.parco.jp/floor/detail/?f=3f&ft=type4','服務／餐飲'):'GO TODAY SHAiRE SALON|Cat Café MOFF',
('南館 B1F','https://nagoya.parco.jp/floor/detail/?f=b1f&ft=type3','服飾'):"BAYCREW'S STORE",
('南館 1F','https://nagoya.parco.jp/floor/detail/?f=1f&ft=type3','服飾'):"BAYCREW'S STORE",
('南館 2F','https://nagoya.parco.jp/floor/detail/?f=2f&ft=type3','服飾'):"BAYCREW'S STORE",
('南館 3F','https://nagoya.parco.jp/floor/detail/?f=3f&ft=type3','服飾'):"BAYCREW'S STORE",
('南館 4F','https://nagoya.parco.jp/floor/detail/?f=4f&ft=type3','服飾'):'WEGO|DESERTSNOW|SPINNS VINTAGE',
('南館 5F','https://nagoya.parco.jp/floor/detail/?f=5f&ft=type3','服飾／餐飲'):'#Riche|riche Natulal..9|kindal|Collabo_Index',
('南館 6F','https://nagoya.parco.jp/floor/detail/?f=6f&ft=type3','音樂'):'島村楽器',
('南館 7F','https://nagoya.parco.jp/floor/detail/?f=7f&ft=type3','活動'):'PARCO SQUARE',
('南館 9F','https://nagoya.parco.jp/floor/detail/?f=9f&ft=type3','活動'):'PARCO HALL',
('南館 10F','https://nagoya.parco.jp/floor/detail/?f=10f&ft=type3','服務／活動'):'petit mignon',
}
for (floor,src,cat),txt in parco_groups.items(): add_group(cur,'parco',floor,txt,src,category=cat)
# Future West 8F: retain bundled seed because it is announced but not yet open on Aug 21.

# --- Mitsukoshi: official BRAND LIST pages. Many are carried brands within a department, so label zone honestly. ---
MITS_SEARCH='https://www.mitsukoshi.mistore.jp/nagoya/shop_search.html'
MITS_BOUT='https://www.mitsukoshi.mistore.jp/nagoya/shops/luxury/boutique.html'
MITS_COS='https://www.mitsukoshi.mistore.jp/nagoya/shops/beauty/cosmetics.html'
MITS_F3='https://www.mitsukoshi.mistore.jp/nagoya/shops/women/fashion3f.html'
MITS_MEN='https://www.mitsukoshi.mistore.jp/nagoya/shops/men/mens.html'
MITS_GOODS='https://www.mitsukoshi.mistore.jp/nagoya/shops/men/goods.html'
MITS_WATCH='https://www.mitsukoshi.mistore.jp/nagoya/shops/jewelry_watch/jewelry_watch.html'
MITS_KIDS='https://www.mitsukoshi.mistore.jp/nagoya/shops/baby_kids/baby_kids.html'

add_group(cur,'mitsukoshi','1F','Tiffany & Co.|Patek Philippe|Boucheron|Berluti|Loewe',MITS_BOUT,'國際精品／BRAND LIST','精品')
add_group(cur,'mitsukoshi','2F','''Akris|Chloé|Comme des Garçons Comme des Garçons|The Row|Saint Laurent|Giorgio Armani|Jil Sander|Stella McCartney|Stone Island|Celine|Sergio Rossi|Tom Ford|Thom Browne|Balenciaga|Foxey|Bottega Veneta|Maison Margiela|Courrèges|Dries Van Noten|Moncler|Rick Owens|Moreau Paris|Donatella Pellini|Alexandre de Paris|Miller Harris|Gianvito Rossi''',MITS_BOUT,'國際精品／BRAND LIST','精品')
add_group(cur,'mitsukoshi','1F','''アクセーヌ|アテニア|ADDICTION|ALBION|RMK|IPSA|Yves Saint Laurent Beauty|SK-II|Estée Lauder|Elegance|MiMC|ORLANE|KANEBO|LUNASOL|COVERMARK|CLARINS|CLINIQUE|Clé de Peau Beauté|GUERLAIN|DECORTÉ|SHISEIDO|Jo Malone London|CHANEL|JILL STUART Beauty|shu uemura|BOBBI BROWN|THREE|DIOR|NARS|HABA|FANCL|PAUL & JOE BEAUTÉ|M·A·C|LANCÔME''',MITS_COS,'化妝品／BRAND LIST','美妝')
add_group(cur,'mitsukoshi','1F','''ISSEY MIYAKE Fragrance|Elie Saab|Goutal|CLEAN|COACH Fragrance|JIMMY CHOO Fragrance|Tommy Hilfiger Fragrance|Dolce & Gabbana Fragrance|Narciso Rodriguez|Parfums de la Bastide|Parle Moi de Parfum|Penhaligon's|Lacoste Fragrance|Lanvin Fragrance|Rochas|Montblanc Fragrance''',MITS_COS,'香水／BRAND LIST','美妝')
add_group(cur,'mitsukoshi','3F','''BAUM UND PFERDGARTEN|BATONER|CEaRET|DUVETICA|GANNI|Hervé Chapelier|HYKE|MAISON KITSUNÉ PARIS|marmors|MICA&DEAL|M・fil|Munich|någonstans|ne Quittez pas|RED CARD TOKYO|SLOANE|TATRAS|three dots|TORRAZZO DONNA|Traditional Weatherwear|upper hights|VIOLAd'ORO|WOOLRICH|YANUK|YOKO CHAN|AKANE UTSUNOMIYA|billtis dix-sept ans|BORDERS at BALCONY|CHONO|DREAM Sister Jane|kotohayokozawa|leinwände|LEUR LOGETTE|MANOF|MARIHA|MARILYN MOON|Merlette|muller of yoshiokubo|MUVEIL|ODAKHA|OHROHEE|PONTI|REKISAMI|RUMCHE|Sister Jane|TSURU By MARIKO OIKAWA|UNDERCOVER|agnès b.|agnès b voyage|OOFOS|Weekend Max Mara|Ermanno Firenze|ALLSAINTS|ORSETTO|Karl Park Lane|Sara mallika|JUNYA WATANABE|Theory|Theory luxe|TICCA|Droite lautreamont|noir kei ninomiya|PLEATS PLEASE ISSEY MIYAKE|Blue Label Crestbridge|Polo Ralph Lauren|Mackintosh Philosophy|me ISSEY MIYAKE|MAYSON GREY|la.f…|R-ISM|LAUTREAMONT|LAUTREAMONT DE CLASSE''',MITS_F3,'婦人服／取扱品牌','服飾')
add_group(cur,'mitsukoshi','3F','''UGG|Clarks|Cole Haan|J&M DAVIDSON|New Balance|Paraboot|HUNTER|FABIO RUSCONI|PELLICO|REGAL|DIANA|Gianvito Rossi|Sergio Rossi|Camper|ECCO|asics WALKING|銀座かねまつ|銀座ヨシノヤ''',MITS_SEARCH,'婦人鞋／取扱品牌','鞋包／飾品')
add_group(cur,'mitsukoshi','4F','''ADIEU TRISTESSE|AMACA|Aquascutum|KEITH|銀座マギー|JUN ASHIDA|49AV.junko shimada|SCAPA|STUDIO PICONE|TABASA|CIVIDINI|NARA CAMICIE|Pal'las Palace|HIROKO KOSHINO|B-THREE|MACKINTOSH LONDON|Leilian|LAURA ASHLEY|23区|ICB|組曲|J.PRESS LADIES|自由区|TO BE CHIC|TRANS WORK|EVEX by KRIZIA''',MITS_SEARCH,'婦人服／取扱品牌','服飾')
add_group(cur,'mitsukoshi','5F','''P.M.D.S.|A.P.C.|PT TORINO|ASPESI|HEVO|WOOLRICH|AUTRY|GUY ROVER|CRIME LONDON|GRAN SASSO|ZANELLATO|giab's ARCHIVIO|GIANNETTO|JOHN SMEDLEY|SYMPATHY OF SOUL|SWEET YEARS|three dots|TATRAS|CIRCOLO 1901|DUCAL'S|DUNO|FILIPPO DE LAURENTIIS|BRIGLIA 1949|HERNO|VOILE BLANCHE|MAISON KITSUNÉ|MONTECORE|YOSHINORI KOTAKE|LARDINI|EDWIN|GOTAIRIKU|J.PRESS|D'URBAN|TAKEO KIKUCHI|NEWYORKER|PAPAS|BLACK LABEL CRESTBRIDGE|Brooks Brothers|BOSS|Polo Ralph Lauren|Mackintosh Philosophy|Mackintosh London|REPLAY|MEN'S BIGI''',MITS_MEN,'紳士服／取扱品牌','服飾')
add_group(cur,'mitsukoshi','5F','''UNTRACK|ultima TOKYO|ace.GENE|大峽製鞄|OFFERMANN|Orobianco|GREGORY|Samsonite|Samsonite Black Label|Samsonite Red|ZERO HALLIBURTON|Dunhill|CIMABUE|TUMI|Neu interesse|Hartmann|FIVE WOODS|BRIC'S|PROTECA|PELLE MORBIDA|Margaret Howell|Mackintosh Philosophy|Montblanc''',MITS_GOODS,'紳士包／旅行用品／取扱品牌','鞋包／飾品')
add_group(cur,'mitsukoshi','6F','''Karimoku|Simmons|airweave|Ralph Lauren Home|Wedgwood|Christofle|Staub|Baccarat|BALMUDA|Le Creuset|Royal Copenhagen|Noritake|T-fal|ZWILLING|Villeroy & Boch''',MITS_SEARCH,'家居／取扱品牌','生活／雜貨')
add_group(cur,'mitsukoshi','6F','''ITA|wicca|EDOX|CASIO|Grand Seiko|Credor|CITIZEN|Chopard|SEIKO|CENTURY|TISSOT|Franck Muller|Breguet|Baume & Mercier|Mauboussin|Raymond Weil|LONGINES|Lazare Diamond|Royal Asscher|EYEVAN|Oakley|Cartier Eyewear|GUCCI Eyewear|Tiffany Eyewear|TOM FORD Eyewear|DITA|Ray-Ban|999.9''',MITS_WATCH,'鐘錶珠寶眼鏡／BRAND LIST','鞋包／飾品')
add_group(cur,'mitsukoshi','7F','''EARTHMAGIC|agnès b. ENFANT|airluv|X-girl|XLARGE KIDS|Garçon la Raison|KP|kladskap|Shirley Temple|zuppa di zucca|sense of wonder|Tromplan|NINO|nuna|fäfä|BEBE CLOSET|Polo Ralph Lauren Children|pom ponette junior|maarook|MIKI HOUSE|moononnon|mezzo piano|mezzo piano junior|MOJI|WASK|Wonder apartment|CYBEX|STOKKE|AIRBUGGY|Ergobaby''',MITS_KIDS,'童裝育兒／BRAND LIST','服飾')
add_group(cur,'mitsukoshi','8F','たんす屋|フォンテーヌ|fini',MITS_SEARCH,'和服／美容','服務／其他')

# --- Matsuzakaya: current 2026 official clearance + restaurant/floor + current notices ---
MAT_CLEAR='https://www.matsuzakaya.co.jp/nagoya/clearance/'
MAT_REST='https://www.matsuzakaya.co.jp/nagoya/restaurant/'
MAT_FLOOR='https://www.matsuzakaya.co.jp/nagoya/floor/'
mat_groups={
('本館 1F','配件','Swarovski'):
'',
('本館 2F','精品','Max Mara'):'',
('本館 3F','精品','Ami Paris|Alexander Wang|Emporio Armani|KENZO|sacai|Jil Sander|PUCCI|MANOLO BLAHNIK|MARNI|Maison Margiela|LEMAIRE|PRADA|Rick Owens|JIMMY CHOO|Canada Goose'):'',
('本館 4F','服飾','HARUNOBUMURATA|CFCL|BLAMINK|ebure|EPOCA THE SHOP|M-i-D|CORCOVADO|CYCLAS|DOUBLE STANDARD CLOTHING|DESIGNWORKS|TENERITA|BLUE LABEL CRESTBRIDGE|BEIGE,|Polo Ralph Lauren|emmi|COLUMN|Theory|Theory luxe|VERMEIL par iéna|KID BLUE|Triumph|Wacoal|Wacoal Nightwear'):'',
('本館 5F','童裝／服飾','ANNA SUI mini|kate spade new york kids|SHIPS KIDS|Tartine et Chocolat|BEBE|Polo Ralph Lauren Children|Bonpoint|mezzo piano|BRAVE KID|Jamie Kay|gelato pique Kids & Baby|Aria Chiara|INDIVI|UNTITLED|Ermanno Scervino|Malo|ONWARD CROSSET Select|SANYO STYLE STORE|Paul Stuart|Mackintosh London|Leilian|LEONARD|Akris|M\'S GRACY|PINK HOUSE'):'',
('本館 6F','鞋履／配件','ECCO|MODE ET JACOMO|ASICS WALKING|銀座かねまつ|銀座ヨシノヤ|ABC-MART GRAND STAGE|CAMPER|+moonbat'):'',
('本館 7F','旅行用品','ACE|Samsonite|JTB'):'',
('北館 GENTA 1F','精品','DSQUARED2|Dolce & Gabbana|GUCCI|MCM'):'',
('北館 GENTA 2F','男裝','TUMI|EPOCA UOMO|Emporio Armani|ZAKKA|BOSS|Polo Ralph Lauren|LANVIN COLLECTION|Dunhill|BLACK LABEL CRESTBRIDGE|LARDINI|Theory Men'):'',
('北館 GENTA 3F','男裝／高爾夫','SY32|Psycho Bunny|PEARLY GATES|Aquascutum|ARAMIS|Cole Haan|Samsonite Black Label|TAKEO KIKUCHI|Baker Street|Paul Stuart|Mackintosh Philosophy|Mackintosh London|RECENT|PAPAS|Mademoiselle NON NON'):'',
('北館 GENTA 4F','高爾夫','PING|adidas Golf|and per se|adabat|St ANDREWS|DEVEREUX GOLF|New Balance Golf|Heal Creek|MUNITALP|PICONE CLUB|MASTER BUNNY EDITION|Ralph Lauren Golf|Resurrection|WAAC|ZOY|BRIEFING GOLF'):'',
('南館 1F','服飾／配件','Desigual|Y’s|kate spade new york|Longchamp|LOEWE|POP MART'):'',
}
for (floor,zone,txt) in mat_groups: add_group(cur,'matsuzakaya',floor,txt,MAT_CLEAR,zone,zone)
# Current cosmetics confirmed by 2026 campaign/current floor guide; keep in searchable dataset.
add_group(cur,'matsuzakaya','本館 1F','''ALBION|SK-II|Sisley|SHISEIDO|FANCL|L'ATELIER DES PARFUMS|CHANEL|DIOR|CLINIQUE|KANEBO|DECORTÉ|IPSA|RMK|Clé de Peau Beauté|BOBBI BROWN|shu uemura|GUERLAIN|SUQQU|L'OCCITANE|La Prairie|La Mer''',MAT_FLOOR,'化妝品／2026樓層確認','美妝')
# Cartier is closed for renovation from 2026-05-22, so intentionally do NOT add as current.
# Restaurants/cafes
mat_rest={
'南館 10F':'あつた蓬莱軒|矢場とん|お肉膳スギモト',
'本館 10F':'すし萬|ビーフオークマ|重慶飯店|アロマフレスカ',
'本館 9F':'銀座アスター|銀座天一|山本屋総本家|柳橋きたろう|叙々苑 名古屋松坂屋店|カトレヤダイニング',
'本館 B1F':'サンマルコ|天むす 千寿 天むす茶屋|東鮓本店|鈴波|赤福茶屋|ケーニヒスクローネ|コーヒーショップ ハマヤ',
'北館 B1F':'石臼挽きそば みや川|ビストロ 渡辺|かきあげ 寿々天|文化洋食店 松坂屋北館店|ボットーネ|築地玉寿司 はなれ|築地玉寿司|Buttery',
'南館 7F':'松栄堂','本館 8F':'カフェ ユニイク','本館 6F':'紅茶専門店 ラティス栄','本館 5F':'gelato pique cafe petit','本館 4F':'HARBS'}
for fl,txt in mat_rest.items(): add_group(cur,'matsuzakaya',fl,txt,MAT_REST,'餐廳／咖啡','餐飲／甜點')

# Read seed/current and merge. Keep all other facilities; replace PARCO current floors with audited curated list while preserving announced West 8F.
seed=json.loads((DATA/'stores.seed.json').read_text(encoding='utf-8'))
# Remove known stale current records for selected facilities, but retain PARCO future announced 8F and Matsuzakaya records not contradicted.
out=[]
for s in seed:
    fac=s.get('facility')
    if fac=='parco':
        if '西館 8F' in s.get('floor',''): out.append(s)
        # all other PARCO floors are rebuilt from current official floor pages
        continue
    if fac=='mitsukoshi':
        # brand lists below supersede current sparse seed, but any existing record will be re-added from curated set
        continue
    if fac=='matsuzakaya':
        # retain seed as supplemental (known current boutiques), except Cartier if ever present
        nm=' '.join(str(s.get(k,'')) for k in ['name_zh','name_en','name_ja'])
        if 'Cartier' in nm or 'カルティエ' in nm: continue
        out.append(s)
        continue
    out.append(s)
out.extend(cur)

# Merge duplicates by facility+floor+normalized main name, preferring richer curated/current records.
merged=[]; idx={}
for s in out:
    main=s.get('name_en') or s.get('name_ja') or s.get('name_zh') or ''
    k=(s.get('facility',''),clean(s.get('floor','')),nk(main))
    if not k[2]: continue
    if k in idx:
        old=merged[idx[k]]
        # merge aliases and fill richer fields
        old['aliases']=list(dict.fromkeys((old.get('aliases') or [])+(s.get('aliases') or [])))
        for f in ['name_zh','name_en','name_ja','zone','category','source_url','verified']:
            if s.get(f): old[f]=s[f]
    else:
        idx[k]=len(merged); merged.append(s)

# Ensure common search aliases for newly important examples and luxury brands.
extra_alias={
'SNIDEL':['Snidel','スナイデル','Snidel 名古屋','Snidel Nagoya'],
'SNIDEL HOME':['スナイデルホーム','Snidel Home'],
'COACH Fragrance':['COACH','Coach','蔻馳','蔻驰'],
'Polo Ralph Lauren':['Ralph Lauren','POLO','拉夫勞倫','拉夫劳伦'],
'TUMI':['途明'],
'DIOR':['Dior','迪奧','迪奥','クリスチャン ディオール'],
'CHANEL':['Chanel','香奈兒','香奈儿','シャネル'],
'GUCCI':['Gucci','古馳','古驰','グッチ'],
'LOEWE':['Loewe','羅意威','罗意威','ロエベ'],
}
for s in merged:
    names=[s.get('name_en',''),s.get('name_ja',''),s.get('name_zh','')]
    for n,als in extra_alias.items():
        if any(n.casefold()==str(x).casefold() for x in names if x):
            s['aliases']=list(dict.fromkeys((s.get('aliases') or [])+als))

# Stable ids
count=Counter()
for s in merged:
    base=re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFKC',s.get('name_en') or s.get('name_ja') or 'shop').lower()).strip('-') or 'shop'
    pre=f"{s['facility']}-{base}"; count[pre]+=1; s['id']=pre if count[pre]==1 else f'{pre}-{count[pre]}'

# Order by facilities.json, floor, name
forder={f['id']:i for i,f in enumerate(json.loads((DATA/'facilities.json').read_text(encoding='utf-8')))}
merged.sort(key=lambda s:(forder.get(s['facility'],999),s.get('floor',''),s.get('name_en') or s.get('name_ja') or ''))

for fn in ['stores.seed.json','stores.json']:
    (DATA/fn).write_text(json.dumps(merged,ensure_ascii=False,indent=2),encoding='utf-8')
print('wrote',len(merged))
for fac,c in Counter(s['facility'] for s in merged).most_common(): print(fac,c)
