#!/usr/bin/env python3
"""Refresh the Sakae guide from official facility directories.

Design goals:
- Never destroy the bundled verified seed when a website changes its HTML.
- Replace a facility only when a parser returns a plausible number of stores.
- Preserve curated Traditional-Chinese/English aliases from the seed.
- Add romaji for newly discovered Japanese-only shops so English-keyboard search works.

This runs in GitHub Actions. It intentionally has no external database.
"""
from __future__ import annotations
import json, re, sys, time, unicodedata
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup, Tag

try:
    from pykakasi import kakasi
    KAKASI = kakasi()
except Exception:
    KAKASI = None

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
TODAY = date.today().isoformat()
UA = "Mozilla/5.0 (compatible; SakaeShoppingGuide/1.0; +GitHub-Pages-static-guide)"
SESSION = requests.Session(); SESSION.headers.update({"User-Agent": UA, "Accept-Language":"ja,en;q=0.8"})

FACILITY_URLS = {
    "central-park": "https://www.centralpark.co.jp/search_kana/",
    "sakaechika": "https://sakaechika.com/floor-map/",
    "mori-chikagai": "https://www.chikashin.com/town/sakae.html",
    "oasis21": "https://www.sakaepark.co.jp/shops/",
    "maruei-galleria": "https://maruei-galleria.jp/?post_type=shop&s=",
    "skyle-nova-melsa": "https://skyle.jp/floor/",
    "lachic": "https://www.lachic.jp/nagoya/shops/floor_01.html",
    "chunichi-building": "https://chunichi-building.jp/shop/floor/1f/",
    "parco": "https://nagoya.parco.jp/floor/",
    "haera": "https://haera.parco.jp/floor/",
    "rayard-hisaya": "https://mitsui-shopping-park.com/urban/hisaya/floorguide.html",
}

MIN_EXPECTED = {
    "central-park": 50, "sakaechika": 20, "mori-chikagai": 35, "oasis21": 20,
    "maruei-galleria": 15, "skyle-nova-melsa": 30, "lachic": 60,
    "chunichi-building": 35, "parco": 180, "haera": 55, "rayard-hisaya": 30,
}

SKIP_TEXT = {
    "home","shop","shops","shop list","menu","close","access","news","event","events","floor map","floor guide",
    "ショップ","ショップ一覧","ショップガイド","フロアガイド","アクセス","イベント","ニュース","詳細はこちら","もっと見る",
    "検索","営業時間","サービス","公式サイト","オンラインストア","施設案内","採用情報","お問い合わせ","改装中"
}

def clean(s: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", s or "")).strip()

def key(s: str) -> str:
    return re.sub(r"[^0-9a-zぁ-んァ-ヶ一-龯]+", "", clean(s).casefold())

def plausible_name(name: str) -> bool:
    n = clean(name)
    if not n or len(n) < 2 or len(n) > 90: return False
    if n.casefold() in SKIP_TEXT: return False
    if re.fullmatch(r"(?:B?\d+F|\d+|TEL:?\s*.*)", n, re.I): return False
    if any(x in n for x in ["Copyright", "プライバシー", "利用規約", "Google", "Instagram", "Facebook"]): return False
    return True

def romanize(s: str) -> str:
    if re.search(r"[A-Za-z]", s): return s
    if not KAKASI: return ""
    try:
        return " ".join(x["hepburn"] for x in KAKASI.convert(s)).strip()
    except Exception: return ""

def fetch(url: str, timeout=25) -> BeautifulSoup:
    r = SESSION.get(url, timeout=timeout); r.raise_for_status(); r.encoding = r.apparent_encoding or r.encoding
    return BeautifulSoup(r.text, "html.parser")

def mk(facility: str, floor: str, name: str, source: str, category="", zone="") -> dict:
    name=clean(name)
    return {"facility":facility,"floor":clean(floor),"zone":clean(zone),"name_ja":name,
            "name_en":romanize(name),"name_zh":name,"aliases":[],"category":clean(category),
            "source_url":source,"verified":TODAY}

def dedupe(items):
    out=[]; seen=set()
    for s in items:
        k=(s["facility"], clean(s.get("floor","")), key(s.get("name_ja") or s.get("name_en") or s.get("name_zh")))
        if not k[2] or k in seen: continue
        seen.add(k); out.append(s)
    return out

def scrape_central_park():
    url=FACILITY_URLS["central-park"]; soup=fetch(url); out=[]
    # Official anchors read like: "No.71 コスメ... AINZ＆TULPE ... TEL:..."
    for a in soup.find_all("a"):
        t=clean(a.get_text(" ", strip=True))
        m=re.match(r"No\.\s*([^ ]*)\s+(.+?)(?:\s+TEL:|$)", t, re.I)
        if not m: continue
        no, body=m.groups()
        # Prefer Latin/Japanese shop title before a repeated reading; category labels are discarded heuristically.
        categories=["レストラン＆カフェ","デリ＆グロッサリー","コスメ＆ビューティーサロン","ファッショングッズ","ファッション","ライフグッズ","サービス・その他"]
        cat=""
        for c in categories:
            if body.startswith(c+" "): cat=c; body=body[len(c):].strip(); break
        # Site often appends katakana reading. Keep the first meaningful phrase; for Latin names preserve words.
        name=body
        if plausible_name(name): out.append(mk("central-park","B1F",name,url,cat,f"店號 {no}" if no else ""))
    return out

def scrape_skyle():
    url=FACILITY_URLS["skyle-nova-melsa"]; soup=fetch(url); out=[]; building="SKYLE / MELSA"; floor=""
    root=soup.find("main") or soup.body or soup
    for el in root.find_all(["h2","h3","a"], recursive=True):
        text=clean(el.get_text(" ",strip=True))
        if el.name=="h2" and "SAKAE NOVA" in text.upper(): building="SAKAE NOVA"; continue
        if el.name=="h3" and re.fullmatch(r"B?\d+F",text,re.I): floor=(building+" "+text if building=="SAKAE NOVA" else text); continue
        if el.name=="a" and floor and plausible_name(text):
            href=el.get("href","")
            if href and ("shop" in href or "floor" not in href):
                # categories/nav are filtered; genuine shop links dominate between floor headings
                if text not in SKIP_TEXT and not re.fullmatch(r"\d+F",text): out.append(mk("skyle-nova-melsa",floor,text,url))
    return dedupe(out)

def scrape_lachic():
    out=[]
    for floor,slug in [("B1F","b1"),("1F","01"),("2F","02"),("3F","03"),("4F","04"),("5F","05"),("6F","06"),("7F","07"),("8F","08")]:
        url=f"https://www.lachic.jp/nagoya/shops/floor_{slug}.html"
        try: soup=fetch(url)
        except Exception: continue
        names=[]
        for img in soup.find_all("img", alt=True):
            alt=clean(img.get("alt"))
            m=re.match(r"\d+[\.．]?\s*(.+)$",alt)
            if m and plausible_name(m.group(1)): names.append(m.group(1))
        # Fallback: headings/text blocks such as "1. ティアラ"
        for tag in soup.find_all(["h3","h4","dt"]):
            m=re.match(r"\d+[\.．]\s*(.+)$",clean(tag.get_text(" ",strip=True)))
            if m and plausible_name(m.group(1)): names.append(m.group(1))
        for n in dict.fromkeys(names): out.append(mk("lachic",floor,n,url))
    return dedupe(out)

def scrape_chunichi():
    out=[]
    for floor,slug in [("B1F","b1"),("1F","1f"),("2F","2f"),("3F","3f"),("4F","4f"),("5F","5f"),("6F","6f"),("7F","7f"),("9F","9f"),("24F","24f")]:
        url=f"https://chunichi-building.jp/shop/floor/{slug}/"
        try: soup=fetch(url)
        except Exception: continue
        for a in soup.find_all("a"):
            text=clean(a.get_text(" ",strip=True)); m=re.match(r"\d+\s+(.+)$",text)
            if not m: continue
            body=m.group(1)
            # Official link appends broad category at the end.
            cats=["食料品・テイクアウト","ファッション雑貨","ライフスタイル","ビューティー","ファッション","サービス","カフェ","レストラン","和食","中華","洋食"]
            cat=""
            for c in cats:
                if body.endswith(" "+c): cat=c; body=body[:-(len(c)+1)].strip(); break
            if plausible_name(body): out.append(mk("chunichi-building",floor,body,url,cat))
    return dedupe(out)

def scrape_mori():
    url=FACILITY_URLS["mori-chikagai"]; soup=fetch(url); out=[]; zone=""
    zones=["北一番街","北二番街","中央一番街","南一番街","南二番街","南三番街","南四番街"]
    root=soup.find("main") or soup.body or soup
    for el in root.find_all(["h2","h3","h4","li"]):
        t=clean(el.get_text(" ",strip=True))
        if t in zones: zone=t; continue
        if el.name=="li" and zone:
            a=el.find("a"); name=clean(a.get_text(" ",strip=True)) if a else re.sub(r"^\d+\s*","",t)
            name=re.sub(r"^\d+\s*","",name).strip()
            if plausible_name(name): out.append(mk("mori-chikagai","B1F",name,url,zone=zone))
    return dedupe(out)

def scrape_oasis():
    url=FACILITY_URLS["oasis21"]; soup=fetch(url); out=[]
    # Shop cards have links with an ordinal and category text. Prefer linked title-like children/attributes.
    for a in soup.find_all("a", href=True):
        href=a.get("href",""); t=clean(a.get_text(" ",strip=True))
        if not t or not ("shop" in href or "shops" in href): continue
        t=re.sub(r"^\d+\s+","",t)
        # Remove common leading category descriptors while preserving store names.
        for prefix in ["ライフグッズ ","キャラクター ","食料品 ","ファッション ","レストラン ","ファストフード・カフェ "]:
            if t.startswith(prefix): t=t[len(prefix):]
        # If HTML contains a heading, it is more reliable than entire card text.
        h=a.find(["h2","h3","h4","strong"])
        if h and plausible_name(clean(h.get_text(" ",strip=True))): t=clean(h.get_text(" ",strip=True))
        if plausible_name(t): out.append(mk("oasis21","B1F／Galaxy Plaza",t,url))
    return dedupe(out)

def scrape_maruei():
    url=FACILITY_URLS["maruei-galleria"]; soup=fetch(url); candidates=[]
    for a in soup.find_all("a",href=True):
        t=clean(a.get_text(" ",strip=True)); href=urljoin(url,a["href"])
        if plausible_name(t) and ("shop" in href or "post_type=shop" in href):
            if t not in SKIP_TEXT and not t.startswith("ショップ"): candidates.append((t,href))
    out=[]
    for name,href in dict.fromkeys(candidates):
        floor=""
        try:
            s=fetch(href); txt=clean(s.get_text(" ",strip=True))
            m=re.search(r"(?:フロア|FLOOR)\s*[:：]?\s*(B?\dF|B?\d+F)",txt,re.I)
            if not m: m=re.search(r"\b([123])F\b",txt)
            if m: floor=m.group(1).upper()
        except Exception: pass
        if floor: out.append(mk("maruei-galleria",floor,name,href))
        time.sleep(.05)
    return dedupe(out)

def scrape_sakaechika():
    url=FACILITY_URLS["sakaechika"]; soup=fetch(url); out=[]
    # Floor map and category pages link each tenant. Collect links whose URL path appears shop-like.
    pages=[url,"https://sakaechika.com/category/fashion/","https://sakaechika.com/category/gourmet/","https://sakaechika.com/category/fashion-goods/","https://sakaechika.com/category/cosmetics-beauty/"]
    seen_pages=set()
    for page in pages:
        try: sp=soup if page==url else fetch(page)
        except Exception: continue
        for a in sp.find_all("a",href=True):
            href=urljoin(page,a["href"]); t=clean(a.get_text(" ",strip=True))
            if not plausible_name(t) or t in SKIP_TEXT: continue
            if any(x in href for x in ["/shop/","/shops/","?shop","/store/"]): out.append(mk("sakaechika","地下街",t,href))
    return dedupe(out)

def scrape_haera():
    """HAERA exposes each floor as a static page and each tenant as /shop/detail/?cd=....

    We read the detail page because flagship boutiques can span multiple floors; the detail
    page provides the canonical floor string (e.g. 1F,2F,3F) instead of generating duplicates.
    """
    base=FACILITY_URLS["haera"]
    detail_urls=[]
    for floor in ["b2f","b1f","1f","2f","3f","4f"]:
        url=f"https://haera.parco.jp/floor/detail/?floor={floor}"
        try: sp=fetch(url)
        except Exception: continue
        for a in sp.find_all("a",href=True):
            href=urljoin(url,a["href"])
            if "/shop/detail/" in href and "cd=" in href:
                detail_urls.append(href)
    out=[]
    aliases={"シャネル":"CHANEL","エルメス":"HERMÈS","ルイ・ヴィトン":"LOUIS VUITTON","カルティエ":"Cartier"}
    for href in dict.fromkeys(detail_urls):
        try: sp=fetch(href)
        except Exception: continue
        h=sp.find("h1")
        if not h: continue
        name=clean(h.get_text(" ",strip=True))
        if name in aliases: name=aliases[name]
        txt=clean(sp.get_text(" ",strip=True))
        m=re.search(r"フロア\s+((?:B?\d+F)(?:\s*[,、/]\s*B?\d+F)*)",txt,re.I)
        floor=m.group(1).replace(",","／").replace("、","／") if m else ""
        if plausible_name(name) and floor: out.append(mk("haera",floor,name,href))
        time.sleep(.04)
    return dedupe(out)


def scrape_rayard():
    """RAYARD Hisaya-odori Park official floor guide.

    The page is structured by ZONE headings and numbered tenant entries.
    Preserve the ZONE + tenant number because it is more useful on site than
    a generic mall floor alone.
    """
    url=FACILITY_URLS["rayard-hisaya"]; soup=fetch(url); out=[]; zone=""
    zone_re=re.compile(r"^ZONE\s*([1-4])$",re.I)
    # The official markup places a shop-number text immediately before a linked store name,
    # then category and floor text. We parse the visible sequence conservatively.
    for heading in soup.find_all(["h2","h3","h4"]):
        t=clean(heading.get_text(" ",strip=True))
        m=zone_re.match(t)
        if m: zone=f"ZONE{m.group(1)}"
        if not zone: continue
    # A more robust pass: read each official shop link and inspect nearby text for number/floor.
    for a in soup.find_all("a",href=True):
        name=clean(a.get_text(" ",strip=True))
        if not plausible_name(name) or name in SKIP_TEXT: continue
        href=urljoin(url,a["href"])
        # Tenant links on this site point to store detail pages.
        if not any(x in href for x in ["/shop/", "storeguide"]): continue
        parent=a.parent
        block=clean(parent.get_text(" ",strip=True)) if parent else name
        # Search a few ancestors when the immediate parent is too small.
        cur=parent
        for _ in range(4):
            if cur is None: break
            txt=clean(cur.get_text(" ",strip=True))
            if re.search(r"\b(?:1F|2F|1F・2F)\b",txt) and re.search(r"(?:ZONE\s*[1-4]|\b\d{1,2}[ab]?\b)",txt,re.I):
                block=txt; break
            cur=cur.parent
        mz=re.search(r"ZONE\s*([1-4])",block,re.I)
        z=f"ZONE{mz.group(1)}" if mz else ""
        mno=re.search(r"(?:^|\s)(\d{1,2}[ab]?)(?:\s|$)",block,re.I)
        mf=re.search(r"(1F・2F|1F|2F)",block,re.I)
        floor=mf.group(1) if mf else ""
        zone_label=(z + (f" · {mno.group(1)}" if mno else "")).strip(" ·")
        if floor: out.append(mk("rayard-hisaya",floor,name,href,zone=zone_label))
    return dedupe(out)

def scrape_parco():
    """Scrape every Nagoya PARCO building/floor explicitly.

    PARCO's generic floor landing page does not reliably expose every tenant link,
    so enumerate East/West/South/midi floor URLs directly. This is deliberately
    conservative: only numbered shop rows that point to /shop/detail/ are kept.
    """
    out=[]
    floors={
        "東館":("type1",["b1f","1f","2f","3f","4f","5f","6f","7f","8f"]),
        "西館":("type2",["b1f","1f","2f","3f","4f","5f","6f","7f","8f"]),
        "南館":("type3",["b1f","1f","2f","3f","4f","5f","6f","7f","8f","9f","10f"]),
        "midi":("type4",["1f","2f","3f"]),
    }
    # Category suffixes visible inside each numbered tenant link.
    suffixes=[
        "レディス・メンズ","メンズ・レディス","レディス","メンズ","キッズ",
        "シューズ","バッグ","ジュエリー","アクセサリー","時計","メガネ・サングラス",
        "化粧品","フレグランス・化粧品","雑貨","キャラクターグッズ","サービス",
        "レストラン＆カフェ","カフェ","食品","映画館","ライブハウス",
        "コンタクトレンズ","歯科","眼科","楽器","ペットショップ",
    ]
    for building,(ft,fs) in floors.items():
        for f in fs:
            url=f"https://nagoya.parco.jp/floor/detail/?f={f}&ft={ft}"
            try: sp=fetch(url)
            except Exception: continue
            floor_label=f"{building} {f.upper()}"
            for a in sp.find_all("a",href=True):
                href=urljoin(url,a["href"])
                if "/shop/detail/" not in href: continue
                text=clean(a.get_text(" ",strip=True))
                m=re.match(r"^\d+\s+(.+)$",text)
                if not m: continue
                body=m.group(1).strip(); cat=""
                # Strip only a recognized trailing category; do not split brand names on spaces.
                for suf in sorted(suffixes,key=len,reverse=True):
                    if body.endswith(" "+suf):
                        body=body[:-(len(suf)+1)].strip(); cat=suf; break
                if plausible_name(body): out.append(mk("parco",floor_label,body,href,cat))
    return dedupe(out)

SCRAPERS={
    "central-park":scrape_central_park,"sakaechika":scrape_sakaechika,"mori-chikagai":scrape_mori,
    "oasis21":scrape_oasis,"maruei-galleria":scrape_maruei,"skyle-nova-melsa":scrape_skyle,
    "lachic":scrape_lachic,"chunichi-building":scrape_chunichi,"parco":scrape_parco,"haera":scrape_haera,
    "rayard-hisaya":scrape_rayard,
}

def preserve_curated(new_items, old_items):
    # Match primarily by normalized store name; keep aliases / curated translations from seed.
    lookup={}
    for s in old_items:
        for n in [s.get("name_ja"),s.get("name_en"),s.get("name_zh"),*(s.get("aliases") or [])]:
            if n: lookup.setdefault(key(n),s)
    for s in new_items:
        old=lookup.get(key(s.get("name_ja", "")))
        if old:
            for field in ["name_en","name_zh","aliases","category"]:
                if old.get(field): s[field]=old[field]
            # Curated underground-street zone / shop number is often more useful than the
            # generic floor returned by a fresh directory scrape. Keep it when available.
            if old.get("zone"): s["zone"]=old["zone"]
    return new_items

def assign_ids(items):
    counts=defaultdict(int)
    for s in items:
        base=re.sub(r"[^a-z0-9]+","-",unicodedata.normalize("NFKC",s.get("name_en") or s.get("name_ja") or "shop").lower()).strip("-") or "shop"
        prefix=f"{s['facility']}-{base}"; counts[prefix]+=1; s["id"]=prefix if counts[prefix]==1 else f"{prefix}-{counts[prefix]}"
    return items

def main():
    seed=json.loads((DATA/"stores.seed.json").read_text(encoding="utf-8"))
    by_fac=defaultdict(list)
    for s in seed: by_fac[s["facility"]].append(s)
    status={"generated":TODAY,"sources":{}}

    for fac,fn in SCRAPERS.items():
        try:
            fresh=dedupe(fn())
            threshold=MIN_EXPECTED.get(fac,5)
            if len(fresh)>=threshold:
                fresh=preserve_curated(fresh,by_fac.get(fac,[])); by_fac[fac]=fresh
                status["sources"][fac]={"ok":True,"count":len(fresh),"url":FACILITY_URLS.get(fac,"")}
                print(f"[OK] {fac}: {len(fresh)}")
            else:
                status["sources"][fac]={"ok":False,"count":len(fresh),"kept_seed":len(by_fac.get(fac,[])),"reason":f"below safety threshold {threshold}"}
                print(f"[KEEP] {fac}: parser got {len(fresh)}, seed {len(by_fac.get(fac,[]))}")
        except Exception as e:
            status["sources"][fac]={"ok":False,"kept_seed":len(by_fac.get(fac,[])),"reason":f"{type(e).__name__}: {e}"}
            print(f"[KEEP] {fac}: {type(e).__name__}: {e}")

    merged=[]
    # Facility order follows facilities.json; unknowns after.
    fac_order=[f["id"] for f in json.loads((DATA/"facilities.json").read_text(encoding="utf-8"))]
    for fac in fac_order: merged.extend(by_fac.get(fac,[]))
    for fac,arr in by_fac.items():
        if fac not in fac_order: merged.extend(arr)
    merged=assign_ids(dedupe(merged))
    (DATA/"stores.json").write_text(json.dumps(merged,ensure_ascii=False,indent=2),encoding="utf-8")
    (DATA/"update_status.json").write_text(json.dumps(status,ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"Wrote {len(merged)} total records")

if __name__=="__main__": main()
