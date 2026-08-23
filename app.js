const DATA_VERSION = "20260823-1";
const PAGE_SIZE = 60;

const CATEGORY_GROUPS = [
  { id: "all", label: "全部分類", icon: "✨", match: () => true },
  { id: "fashion", label: "精品／服飾", icon: "👜", match: c => /精品|服飾|古著/.test(c) },
  { id: "beauty", label: "美妝／藥妝", icon: "💄", match: c => /美妝|藥妝|藥局|美容|假髮|理髮|按摩|伸展/.test(c) },
  { id: "character", label: "角色／動漫", icon: "🧸", match: c => /角色|主題|扭蛋|收藏|拍貼|韓國商品/.test(c) },
  { id: "food", label: "餐飲／甜點", icon: "🍽️", match: c => /餐飲|咖啡|甜點|食品|烘焙|熟食|飲料|壽司|拉麵|燒肉|鰻魚|速食|酒吧|水果|茶|糖果|飯糰|超市|便利商店/.test(c) },
  { id: "goods", label: "生活／雜貨", icon: "🏠", match: c => /生活雜貨|雜貨|百元|書店|花店|手作|藝廊|寵物/.test(c) },
  { id: "accessories", label: "鞋包／飾品", icon: "👟", match: c => /鞋|配件|飾品|珠寶|鐘錶|眼鏡/.test(c) },
  { id: "sports", label: "運動／戶外", icon: "🏕️", match: c => /運動|戶外|高爾夫|健身/.test(c) },
  { id: "digital", label: "3C／相機", icon: "📱", match: c => /3C|相機|電信|手機/.test(c) },
  { id: "service", label: "服務／其他", icon: "🧾", match: c => /服務|交通|ATM|金融|外幣|旅行|票券|修繕|汽車|活動|醫療/.test(c) }
];

const CHARACTER_NAME_RE = /pokemon|pokémon|ポケモン|寶可夢|宝可梦|ちいかわ|chiikawa|kirby|カービィ|卡比|kiddy|キデイ|animate|アニメイト|jump shop|ジャンプショップ|sanrio|サンリオ|snoopy|スヌーピー|miffy|ミッフィー|disney|ディズニー|ghibli|ジブリ/i;

const state = {
  stores: [], facilities: [], activeFacility: "all", activeCategory: "all",
  query: "", showAll: false, visibleLimit: PAGE_SIZE, sharedStoreId: ""
};
const $ = (s) => document.querySelector(s);
const els = {};

function normalizeText(value="") {
  return String(value)
    .normalize("NFKC")
    .toLocaleLowerCase("zh-Hant")
    .normalize("NFD").replace(/[\u0300-\u036f]/g, "")
    .replace(/[・･·'’‘`"“”&＆+＋/／\\()（）\[\]【】{}<>〈〉《》,，.。:：;；!！?？\-_\s]/g, "");
}
function hiraKatakanaFold(value="") { return value.replace(/[ァ-ヶ]/g, ch => String.fromCharCode(ch.charCodeAt(0) - 0x60)); }
function norm(value="") { return hiraKatakanaFold(normalizeText(value)); }
function facilityById(id) { return state.facilities.find(f => f.id === id); }
function displayName(s) { return s.name_zh || s.name_en || s.name_ja; }
function altNames(s) {
  const names = [s.name_en, s.name_ja, ...(s.aliases || [])].filter(Boolean);
  return [...new Set(names)].filter(n => norm(n) !== norm(displayName(s))).slice(0,4).join(" · ");
}
function searchableStore(s) {
  const f = facilityById(s.facility) || {};
  return [s.name_zh,s.name_en,s.name_ja,...(s.aliases||[]),s.category,s.floor,s.zone,
    f.name_zh,f.name_en,f.name_ja,f.exit].filter(Boolean).join(" | ");
}
function scoreStore(s, q) {
  const nq = norm(q); if (!nq) return 0;
  const names=[s.name_zh,s.name_en,s.name_ja,...(s.aliases||[])].filter(Boolean).map(norm);
  let score=0;
  for(const n of names){if(n===nq) score=Math.max(score,120); else if(n.startsWith(nq)) score=Math.max(score,90); else if(n.includes(nq)) score=Math.max(score,65);}
  const h=norm(searchableStore(s));
  if(h.includes(nq)) score=Math.max(score,35);
  const tokens=q.trim().split(/\s+/).map(norm).filter(Boolean);
  if(tokens.length>1 && tokens.every(t=>h.includes(t))) score+=25;
  return score;
}
function escapeHtml(v="") { return String(v).replace(/[&<>'"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;","'":"&#39;",'"':"&quot;"}[c])); }
function highlight(text, q) {
  if(!q) return escapeHtml(text);
  const raw=String(text); const i=raw.toLocaleLowerCase().indexOf(q.toLocaleLowerCase());
  if(i<0) return escapeHtml(raw);
  return `${escapeHtml(raw.slice(0,i))}<mark>${escapeHtml(raw.slice(i,i+q.length))}</mark>${escapeHtml(raw.slice(i+q.length))}`;
}
function groupForStore(s){
  const c=s.category||"";
  if(CHARACTER_NAME_RE.test([s.name_zh,s.name_en,s.name_ja,...(s.aliases||[])].filter(Boolean).join(" "))) return CATEGORY_GROUPS.find(g=>g.id==="character");
  return CATEGORY_GROUPS.find(g=>g.id!=="all" && g.match(c)) || {id:"other",label:c||"其他／未分類",icon:"🏷️"};
}
function storeMatchesCategory(s,id){
  if(id==="all") return true;
  return groupForStore(s).id===id;
}
function showToast(message){
  els.toast.textContent=message; els.toast.classList.add("show");
  clearTimeout(showToast.t); showToast.t=setTimeout(()=>els.toast.classList.remove("show"),2200);
}
async function shareUrl(title,url){
  try{
    if(navigator.share){ await navigator.share({title,url}); return; }
    await navigator.clipboard.writeText(url); showToast("網址已複製，可以貼給同行者");
  }catch(err){ if(err?.name!=="AbortError") showToast("無法自動複製，請直接複製網址列"); }
}
function baseUrl(){
  return `${location.origin}${location.pathname}`;
}
function storeShareUrl(s){
  const u=new URL(baseUrl());
  // Stable ID keeps same-name branches exact; q is a compatibility fallback if data changes.
  u.searchParams.set("store",s.id);
  u.searchParams.set("q",displayName(s));
  return u.toString();
}
function resetSearchFilters(){
  state.activeFacility="all";
  state.activeCategory="all";
  state.showAll=false;
  state.visibleLimit=PAGE_SIZE;
  state.sharedStoreId="";
  document.querySelectorAll(".filter-chip").forEach(b=>{const active=b.dataset.id==="all";b.classList.toggle("active",active);b.setAttribute("aria-pressed",String(active));});
  document.querySelectorAll(".category-chip").forEach(b=>{const active=b.dataset.id==="all";b.classList.toggle("active",active);b.setAttribute("aria-pressed",String(active));});
  document.querySelectorAll(".map-pin,.legend-item").forEach(b=>b.classList.remove("active"));
  if(els.selectedFacility){
    els.selectedFacility.innerHTML='<p class="muted">點地圖上的標記或下方圖例，可查看百貨入口與地下街出口。</p>';
  }
}
function cleanUrlState(){
  history.replaceState(null,"",baseUrl());
}
function visibleFacilities(){ return state.facilities.filter(f=>f.map_pin); }
function mapIndexById(id){ return visibleFacilities().findIndex(f=>f.id===id)+1; }
function mapIndexBadge(id){ const n=mapIndexById(id); return n>0 ? `${n} 號` : "未標"; }

function updateSearchMode(){
  const active=Boolean(state.query.trim());
  document.body.classList.toggle("search-active", active);
  if(!active){
    document.body.classList.remove("filter-open","map-open");
    if(els.searchFilterBtn) els.searchFilterBtn.setAttribute("aria-expanded","false");
  }
}
function closeSearchExtras(){
  document.body.classList.remove("filter-open","map-open");
  if(els.searchFilterBtn) els.searchFilterBtn.setAttribute("aria-expanded","false");
}

async function loadData(){
  const [facRes,storeRes] = await Promise.all([
    fetch(`data/facilities.json?v=${DATA_VERSION}`,{cache:"no-store"}),
    fetch(`data/stores.json?v=${DATA_VERSION}`,{cache:"no-store"})
  ]);
  if(!facRes.ok || !storeRes.ok) throw new Error("資料檔載入失敗");
  state.facilities=await facRes.json(); state.stores=await storeRes.json();

  // Accept both the new exact-store URL and legacy ?q= links already shared in chats.
  const params=new URLSearchParams(location.search);
  const requestedStore=params.get("store") || "";
  const exactStore=state.stores.find(store=>store.id===requestedStore);
  const sharedQuery=params.get("q") || (exactStore ? displayName(exactStore) : "");
  state.activeFacility="all";
  state.activeCategory="all";
  state.showAll=false;
  state.visibleLimit=PAGE_SIZE;
  state.sharedStoreId=exactStore?.id || "";
  state.query=sharedQuery || "";
  if(state.query){ els.searchInput.value=state.query; els.clearBtn.hidden=false; }
  if(exactStore){
    history.replaceState(null,"",storeShareUrl(exactStore));
  }else if(state.query){
    const legacyUrl=new URL(baseUrl());
    legacyUrl.searchParams.set("q",state.query);
    history.replaceState(null,"",legacyUrl);
  }else{
    cleanUrlState();
  }
  updateSearchMode();

  initFilters(); initCategoryFilters(); renderPins(); renderMapLegend(); renderFacilityCards();
  const dates=state.stores.map(s=>s.verified).filter(Boolean).sort();
  const latest=dates.at(-1) || "";
  els.dataStatus.textContent=`目前收錄 ${state.stores.length.toLocaleString()} 筆店家／品牌${latest?` · 資料日期 ${latest}`:""}`;
  els.footerUpdated.textContent=latest?`Data: ${latest}`:"";
  els.resultsPanel.setAttribute("aria-busy","false");
  if(state.activeFacility!=="all") showFacilityDetail(state.activeFacility);
  if(state.query || state.activeFacility!=="all" || state.activeCategory!=="all") renderResults();
}
function initFilters(){
  els.facilityFilters.innerHTML="";
  els.facilityFilters.append(makeFilter("all","全部商場"));
  for(const f of state.facilities){
    const count=state.stores.filter(s=>s.facility===f.id).length;
    if(!count && !["apple-sakae","donki-sakae"].includes(f.id)) continue;
    const idx = mapIndexById(f.id);
    els.facilityFilters.append(makeFilter(f.id, `${idx?`${idx}・`:""}${f.name_zh} ${count?`(${count})`:""}`));
  }
}
function makeFilter(id,label){
  const b=document.createElement("button"); b.type="button"; b.className="filter-chip"+(state.activeFacility===id?" active":"");
  b.textContent=label; b.dataset.id=id; b.setAttribute("aria-pressed",String(state.activeFacility===id)); b.addEventListener("click",()=>setFacility(id,true)); return b;
}
function initCategoryFilters(){
  els.categoryFilters.innerHTML="";
  for(const g of CATEGORY_GROUPS){
    const count=g.id==="all"?state.stores.length:state.stores.filter(s=>storeMatchesCategory(s,g.id)).length;
    const b=document.createElement("button"); b.type="button"; b.className="category-chip"+(state.activeCategory===g.id?" active":""); b.dataset.id=g.id;
    b.setAttribute("aria-pressed",String(state.activeCategory===g.id));
    b.innerHTML=`<span class="category-icon">${g.icon}</span><span><b>${escapeHtml(g.label)}</b><small>${count.toLocaleString()} 間</small></span>`;
    b.addEventListener("click",()=>setCategory(g.id)); els.categoryFilters.append(b);
  }
}
function setFacility(id, showStores=false){
  state.activeFacility=id; if(showStores) state.showAll=true;
  state.visibleLimit=PAGE_SIZE;
  state.sharedStoreId="";
  document.querySelectorAll(".filter-chip").forEach(b=>{const active=b.dataset.id===id;b.classList.toggle("active",active);b.setAttribute("aria-pressed",String(active));});
  document.querySelectorAll(".map-pin").forEach(b=>b.classList.toggle("active",b.dataset.id===id));
  document.querySelectorAll(".legend-item").forEach(b=>b.classList.toggle("active",b.dataset.id===id));
  if(id!=="all") showFacilityDetail(id);
  syncUrl(); renderResults();
}
function setCategory(id){
  state.activeCategory=id; state.showAll=true;
  state.visibleLimit=PAGE_SIZE;
  state.sharedStoreId="";
  document.querySelectorAll(".category-chip").forEach(b=>{const active=b.dataset.id===id;b.classList.toggle("active",active);b.setAttribute("aria-pressed",String(active));});
  syncUrl(); renderResults();
}
function filteredStores(){
  let arr=state.stores;
  if(state.activeFacility!=="all") arr=arr.filter(s=>s.facility===state.activeFacility);
  if(state.activeCategory!=="all") arr=arr.filter(s=>storeMatchesCategory(s,state.activeCategory));
  if(state.sharedStoreId){
    const exact=arr.find(s=>s.id===state.sharedStoreId);
    return exact ? [exact] : [];
  }
  if(state.query.trim()) return arr.map(s=>({s,score:scoreStore(s,state.query)})).filter(x=>x.score>0).sort((a,b)=>b.score-a.score || displayName(a.s).localeCompare(displayName(b.s),"zh-Hant")).map(x=>x.s);
  return state.showAll ? [...arr].sort((a,b)=> (a.facility+a.floor+displayName(a)).localeCompare(b.facility+b.floor+displayName(b),"zh-Hant")) : [];
}
function updateMapForResults(results){
  const matched = new Set((results || []).map(s => s.facility));
  const searching = Boolean(state.query.trim());
  document.querySelectorAll(".map-pin").forEach(pin => {
    const hit = searching && matched.has(pin.dataset.id);
    pin.classList.toggle("match", hit);
    pin.classList.toggle("dim", searching && matched.size > 0 && !hit);
    if(!searching) pin.classList.remove("match","dim");
  });
  document.querySelectorAll(".legend-item").forEach(item => {
    const hit = searching && matched.has(item.dataset.id);
    item.classList.toggle("match", hit);
    item.classList.toggle("dim", searching && matched.size > 0 && !hit);
    if(!searching) item.classList.remove("match","dim");
  });
  if(searching && matched.size === 1){
    const id=[...matched][0];
    showFacilityDetail(id);
  }
}
function upcomingLabel(s){
  if(s.status!=="upcoming" || !s.open_date) return "";
  const parts=String(s.open_date).split("-").map(Number);
  if(parts.length!==3 || parts.some(Number.isNaN)) return "即將開幕";
  return `預計 ${parts[1]}/${parts[2]} 開幕`;
}
function renderResults(){
  const allResults=filteredStores(); els.results.innerHTML="";
  updateMapForResults(allResults);
  const hasIntent=state.query.trim() || state.showAll || state.activeFacility!=="all" || state.activeCategory!=="all" || state.sharedStoreId;
  els.emptyState.classList.toggle("hidden",hasIntent && allResults.length>0);
  if(hasIntent && !allResults.length){els.emptyState.classList.remove("hidden");els.emptyState.innerHTML="<div class=\"empty-illustration\">🔍</div><strong>找不到符合店家。</strong><span>可改用英文／日文原名，或切回「全部分類」再找。</span>";}
  else if(!hasIntent){els.emptyState.innerHTML="<div class=\"empty-illustration\">🛍️</div><strong>先輸入品牌名稱。</strong><span>中、英、日文皆可；也可以點分類或地圖上的設施直接找。</span>";}
  els.resultCount.textContent=`${allResults.length.toLocaleString()} 筆`;
  let title=state.query?`「${state.query}」搜尋結果`:"全部店家";
  if(state.sharedStoreId) title="分享的店家";
  if(!state.query && state.activeFacility!=="all") title=facilityById(state.activeFacility)?.name_zh || title;
  if(!state.query && state.activeCategory!=="all") title=CATEGORY_GROUPS.find(g=>g.id===state.activeCategory)?.label || title;
  els.resultsTitle.textContent=title;
  const visible=allResults.slice(0,state.visibleLimit);
  for(const s of visible){els.results.append(renderStoreCard(s));}
  if(visible.length<allResults.length){
    const more=document.createElement("button");
    more.type="button";
    more.className="load-more";
    const remaining=allResults.length-visible.length;
    more.textContent=`再顯示 ${Math.min(PAGE_SIZE,remaining).toLocaleString()} 筆（尚有 ${remaining.toLocaleString()} 筆）`;
    more.addEventListener("click",()=>{state.visibleLimit+=PAGE_SIZE;renderResults();});
    els.results.append(more);
  }
}
function renderStoreCard(s){
  const f=facilityById(s.facility)||{}; const g=groupForStore(s); const card=document.createElement("article"); card.className="result-card";
  const aliases=altNames(s); const source=s.source_url || f.shop_url || f.official_url; const mapNo=mapIndexById(s.facility); const upcoming=upcomingLabel(s);
  card.innerHTML=`<div class="result-top"><div><div class="result-tags"><span class="category-pill">${g.icon} ${escapeHtml(g.label)}</span>${mapNo?`<span class="mapno-pill">地圖 ${mapNo} 號</span>`:""}${s.zone?`<span class="zone-pill">${escapeHtml(s.zone)}</span>`:""}${upcoming?`<span class="status-pill">${escapeHtml(upcoming)}</span>`:""}</div><div class="result-name">${highlight(displayName(s),state.query)}</div>${aliases?`<div class="result-alt">${escapeHtml(aliases)}</div>`:""}</div><span class="floor-badge">${escapeHtml(s.floor||"樓層未標")}</span></div>
    <div class="route-summary">
      <div class="route-row"><span class="route-icon">🏬</span><div class="route-text"><strong>${escapeHtml(f.name_zh||s.facility)}</strong><small>${mapNo?`榮商圈地圖第 ${mapNo} 號標記`:""}</small></div></div>
      <div class="route-row"><span class="route-icon">🚇</span><div class="route-text"><strong>${escapeHtml(f.exit||"入口資料未標")}</strong><small>${escapeHtml(f.station||"")}</small></div></div>
    </div>
    <div class="route-line">${f.route?escapeHtml(f.route):""}</div>
    <div class="result-actions"><button type="button" data-map aria-label="在地圖顯示 ${escapeHtml(displayName(s))}">🗺️ 看地圖</button><button type="button" data-share aria-label="分享 ${escapeHtml(displayName(s))}">🔗 分享這家</button>${source?`<a href="${escapeHtml(source)}" target="_blank" rel="noopener noreferrer">官方來源 ↗</a>`:""}</div>`;
  const focus=()=>{showFacilityDetail(s.facility);highlightPin(s.facility);};
  card.querySelector("[data-map]")?.addEventListener("click",e=>{
    e.stopPropagation();
    focus();
    if(window.matchMedia("(max-width: 960px)").matches){
      requestAnimationFrame(()=>els.mapPanel.scrollIntoView({behavior:"smooth",block:"start"}));
    }
    showToast(mapNo?`已標示地圖 ${mapNo} 號`:`已標示地圖`);
  });
  card.querySelector("[data-share]")?.addEventListener("click",e=>{e.stopPropagation();shareUrl(`${displayName(s)}｜名古屋榮購物攻略`,storeShareUrl(s));});
  return card;
}
function renderPins(){
  for(const target of [els.mapPins,els.dialogMapPins]){
    target.innerHTML="";
    visibleFacilities().forEach((f,i)=>{
      const b=document.createElement("button");
      b.type="button";
      b.className="map-pin";
      b.dataset.id=f.id;
      b.dataset.name=`${i+1}｜${f.name_zh}`;
      b.textContent=i+1;
      b.style.left=f.map_pin.x+"%";
      b.style.top=f.map_pin.y+"%";
      b.title=`${i+1}. ${f.name_zh}`;
      b.setAttribute("aria-label",`地圖 ${i+1} 號：${f.name_zh}`);
      b.addEventListener("click",()=>{setFacility(f.id,true);showFacilityDetail(f.id);if(target===els.dialogMapPins) els.mapDialog.close();});
      target.append(b);
    });
  }
}
function highlightPin(id){
  document.querySelectorAll(".map-pin").forEach(b=>b.classList.toggle("active",b.dataset.id===id));
  document.querySelectorAll(".legend-item").forEach(b=>b.classList.toggle("active",b.dataset.id===id));
}
function renderMapLegend(){
  els.mapLegend.innerHTML="";
  visibleFacilities().forEach((f,i)=>{
    const b=document.createElement("button"); b.type="button"; b.className="legend-item"; b.dataset.id=f.id;
    b.innerHTML=`<span>${i+1}</span>${escapeHtml(f.name_zh)}`;
    b.addEventListener("click",()=>{setFacility(f.id,true);showFacilityDetail(f.id);highlightPin(f.id);});
    els.mapLegend.append(b);
  });
}
function showFacilityDetail(id){
  const f=facilityById(id); if(!f)return;
  const idx=mapIndexById(id);
  els.selectedFacility.innerHTML=`<h3>${idx?`<span class="facility-index">${idx}</span>`:""}${escapeHtml(f.name_zh)}</h3><span class="exit">🚇 ${escapeHtml(f.exit)}</span><p>${escapeHtml(f.route)}</p><p class="muted">${idx?`地圖第 ${idx} 號標記 · `:""}${escapeHtml(f.station)}${f.address?` · ${escapeHtml(f.address)}`:""}</p>${f.note?`<p class="facility-note">${escapeHtml(f.note)}</p>`:""}${f.shop_url?`<p><a class="official-link" href="${escapeHtml(f.shop_url)}" target="_blank" rel="noopener noreferrer">查看官方樓層／店鋪頁 ↗</a></p>`:""}`;
}
function renderFacilityCards(){
  els.facilityCards.innerHTML="";
  for(const f of state.facilities){
    const idx=mapIndexById(f.id);
    const c=document.createElement("article"); c.className="facility-card";
    const img=f.map_pin?`<div class="facility-thumb" role="img" aria-label="${escapeHtml(f.name_zh)}在榮商圈地圖上的位置" style="background-image:url(assets/sakae-map.svg);background-position:${f.map_pin.x}% ${f.map_pin.y}%"><span class="thumb-pin">${idx || '●'}</span></div>`:`<div class="facility-thumb fallback" aria-hidden="true">🏬</div>`;
    c.innerHTML=`${img}<div class="facility-card-body"><h3>${idx?`${idx}. `:""}${escapeHtml(f.name_zh)}</h3><div class="exit">🚇 ${escapeHtml(f.exit)}</div><p>${escapeHtml(f.route)}</p><button type="button">看這館店家 →</button></div>`;
    c.querySelector("button").addEventListener("click",()=>{setFacility(f.id,true);els.searchSection.scrollIntoView({behavior:"smooth"});});
    els.facilityCards.append(c);
  }
}
function syncUrl(){
  // 不把搜尋、百貨、分類寫進網址。重新開啟或重新整理時就不會沿用上一次狀態。
  cleanUrlState();
}
function setLargeTextMode(enabled){
  document.body.classList.toggle("large-text-mode",enabled); els.largeTextBtn.setAttribute("aria-pressed",String(enabled));
  els.largeTextBtn.textContent=enabled?"A− 一般字體":"A+ 大字模式"; localStorage.setItem("largeTextMode",enabled?"1":"0");
}
function bind(){
  Object.assign(els,{searchForm:$("#searchForm"),searchInput:$("#searchInput"),clearBtn:$("#clearBtn"),quickSearch:$("#quickSearch"),facilityFilters:$("#facilityFilters"),categoryFilters:$("#categoryFilters"),dataStatus:$("#dataStatus"),showAllBtn:$("#showAllBtn"),results:$("#results"),resultsPanel:document.querySelector(".results-panel"),resultsTitle:$("#resultsTitle"),searchFilterBtn:$("#searchFilterBtn"),resultCount:$("#resultCount"),emptyState:$("#emptyState"),searchSection:$("#searchSection"),mapPanel:$("#mapPanel"),mapPins:$("#mapPins"),selectedFacility:$("#selectedFacility"),mapLegend:$("#mapLegend"),facilityCards:$("#facilityCards"),footerUpdated:$("#footerUpdated"),mapDialog:$("#mapDialog"),dialogMapPins:$("#dialogMapPins"),largeTextBtn:$("#largeTextBtn"),shareSiteBtn:$("#shareSiteBtn"),toast:$("#toast")});
  els.searchForm.addEventListener("submit",e=>{
    e.preventDefault();
    clearTimeout(bind.searchTimer);
    state.sharedStoreId="";
    state.visibleLimit=PAGE_SIZE;
    state.query=els.searchInput.value.trim();
    closeSearchExtras();
    updateSearchMode();
    renderResults();
    els.searchInput.blur();
  });
  els.searchInput.addEventListener("input",()=>{
    // 保留使用者先選好的設施與分類，讓「先篩選、再搜尋」確實成立。
    state.sharedStoreId="";
    state.visibleLimit=PAGE_SIZE;
    closeSearchExtras();
    state.query=els.searchInput.value.trim();
    els.clearBtn.hidden=!state.query;
    clearTimeout(bind.searchTimer);
    bind.searchTimer=setTimeout(()=>{
      syncUrl();
      updateSearchMode();
      renderResults();
    },180);
  });
  els.searchInput.addEventListener("search",()=>{
    clearTimeout(bind.searchTimer);
    state.sharedStoreId="";
    state.visibleLimit=PAGE_SIZE;
    state.query=els.searchInput.value.trim();
    closeSearchExtras();
    updateSearchMode();
    renderResults();
  });
  els.clearBtn.addEventListener("click",()=>{
    clearTimeout(bind.searchTimer);
    els.searchInput.value=""; state.query=""; resetSearchFilters(); els.clearBtn.hidden=true; syncUrl(); closeSearchExtras(); updateSearchMode(); renderResults(); els.searchInput.focus();
  });
  els.quickSearch.addEventListener("click",e=>{
    const b=e.target.closest("button[data-q]");if(!b)return;
    clearTimeout(bind.searchTimer);
    resetSearchFilters();
    closeSearchExtras();
    els.searchInput.value=b.dataset.q; state.query=b.dataset.q; els.clearBtn.hidden=false; syncUrl(); updateSearchMode(); renderResults();
  });
  els.showAllBtn.addEventListener("click",()=>{
    clearTimeout(bind.searchTimer);
    resetSearchFilters();
    state.query=""; els.searchInput.value=""; els.clearBtn.hidden=true; state.showAll=true; state.visibleLimit=PAGE_SIZE; syncUrl(); closeSearchExtras(); updateSearchMode(); renderResults();
  });
  els.searchFilterBtn?.addEventListener("click",()=>{
    const open=!document.body.classList.contains("filter-open");
    document.body.classList.toggle("filter-open",open);
    els.searchFilterBtn.setAttribute("aria-expanded",String(open));
  });
  $("#openMapBtn").addEventListener("click",()=>els.mapDialog.showModal()); $("#closeMapBtn").addEventListener("click",()=>els.mapDialog.close());
  els.mapDialog.addEventListener("click",e=>{if(e.target===els.mapDialog)els.mapDialog.close();});
  els.largeTextBtn.addEventListener("click",()=>setLargeTextMode(!document.body.classList.contains("large-text-mode")));
  els.shareSiteBtn.addEventListener("click",()=>shareUrl("名古屋榮百貨品牌搜尋",location.href));
  setLargeTextMode(localStorage.getItem("largeTextMode")==="1");
}

document.addEventListener("DOMContentLoaded",async()=>{
  bind();
  try{await loadData();}
  catch(err){
    console.error(err);
    els.resultsPanel.setAttribute("aria-busy","false");
    els.dataStatus.textContent="資料暫時無法載入，請稍後重新整理。";
  }
});

if("serviceWorker" in navigator){
  window.addEventListener("load",()=>navigator.serviceWorker.register(`sw.js?v=${DATA_VERSION}`).catch(err=>console.warn("離線快取未啟用",err)));
}
