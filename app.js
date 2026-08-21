const DATA_VERSION = "20260821-ui6";

const CATEGORY_GROUPS = [
  { id: "all", label: "全部分類", icon: "✨", match: () => true },
  { id: "fashion", label: "精品／服飾", icon: "👜", match: c => /精品|服飾|古著/.test(c) },
  { id: "beauty", label: "美妝／藥妝", icon: "💄", match: c => /美妝|藥妝|藥局|美容|假髮|理髮|按摩|伸展/.test(c) },
  { id: "character", label: "角色／動漫", icon: "🧸", match: c => /角色|主題|扭蛋|收藏|拍貼|韓國商品/.test(c) },
  { id: "food", label: "餐飲／甜點", icon: "🍽️", match: c => /餐飲|咖啡|甜點|食品|烘焙|熟食|飲料|壽司|拉麵|燒肉|鰻魚|速食|酒吧|水果|茶|糖果|飯糰|超市|便利商店/.test(c) },
  { id: "goods", label: "生活／雜貨", icon: "🏠", match: c => /生活雜貨|雜貨|百元|書店|花店|手作|藝廊|寵物/.test(c) },
  { id: "accessories", label: "鞋包／飾品", icon: "👟", match: c => /鞋|配件|飾品|珠寶|鐘錶|眼鏡/.test(c) },
  { id: "digital", label: "3C／相機", icon: "📱", match: c => /3C|相機|電信|手機/.test(c) },
  { id: "service", label: "服務／其他", icon: "🧾", match: c => /服務|交通|ATM|金融|外幣|旅行|票券|修繕|健身|汽車|活動/.test(c) }
];

const CHARACTER_NAME_RE = /pokemon|pokémon|ポケモン|寶可夢|宝可梦|ちいかわ|chiikawa|kirby|カービィ|卡比|kiddy|キデイ|animate|アニメイト|jump shop|ジャンプショップ|sanrio|サンリオ|snoopy|スヌーピー|miffy|ミッフィー|disney|ディズニー|ghibli|ジブリ/i;

const state = {
  stores: [], facilities: [], activeFacility: "all", activeCategory: "all",
  query: "", showAll: false, filterQuery: null, filterOpen: false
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
  const nq = norm(q); if (!nq) return 1;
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
function storeShareUrl(s){
  const u=new URL(location.href); u.search="";
  u.searchParams.set("q",displayName(s));
  return u.toString();
}
function visibleFacilities(){ return state.facilities.filter(f=>f.map_pin); }
function mapIndexById(id){ return visibleFacilities().findIndex(f=>f.id===id)+1; }
function mapIndexBadge(id){ const n=mapIndexById(id); return n>0 ? `${n} 號` : "未標"; }


function resetScope({keepPending=false}={}){
  state.activeFacility="all";
  state.activeCategory="all";
  state.showAll=false;
  state.filterQuery=keepPending ? "__pending__" : null;
  document.querySelectorAll(".filter-chip").forEach(b=>b.classList.toggle("active",b.dataset.id==="all"));
  document.querySelectorAll(".category-chip").forEach(b=>b.classList.toggle("active",b.dataset.id==="all"));
}
function setFilterOpen(open){
  state.filterOpen=!!open;
  document.body.classList.toggle("filter-open",state.filterOpen);
  if(els.searchFilterBtn){
    els.searchFilterBtn.setAttribute("aria-expanded",String(state.filterOpen));
    els.searchFilterBtn.textContent=state.filterOpen?"收起篩選":"篩選";
  }
}
function setSearchMode(active){
  document.body.classList.toggle("search-mode",!!active);
  if(!active) setFilterOpen(false);
  if(els.searchFilterBtn) els.searchFilterBtn.hidden=!active;
}
function matchedFacilityIds(results){
  return [...new Set(results.map(s=>s.facility))].filter(id=>facilityById(id)?.map_pin);
}
function focusMapOnFacilities(ids){
  if(!ids?.length || !els.mapWrap || !els.mapCanvas) return;
  const ys=ids.map(id=>facilityById(id)?.map_pin?.y).filter(v=>Number.isFinite(v));
  if(!ys.length) return;
  requestAnimationFrame(()=>{
    const canvasH=els.mapCanvas.scrollHeight;
    const viewH=els.mapWrap.clientHeight;
    if(!canvasH || !viewH || canvasH<=viewH){ els.mapWrap.scrollTop=0; return; }
    const centerY=(ys.reduce((a,b)=>a+b,0)/ys.length)/100*canvasH;
    els.mapWrap.scrollTop=Math.max(0,Math.min(canvasH-viewH,centerY-viewH/2));
  });
}
function updateSearchMap(results){
  if(!state.query.trim()){
    document.querySelectorAll("#mapPins .map-pin, #dialogMapPins .map-pin").forEach(pin=>{
      pin.classList.remove("search-match","search-dim","active");
    });
    document.querySelectorAll(".legend-item").forEach(item=>item.classList.remove("search-match","search-dim","active"));
    if(els.mapWrap) els.mapWrap.scrollTop=0;
    return;
  }
  const ids=matchedFacilityIds(results);
  const idSet=new Set(ids);
  document.querySelectorAll("#mapPins .map-pin, #dialogMapPins .map-pin").forEach(pin=>{
    const matched=idSet.has(pin.dataset.id);
    pin.classList.toggle("search-match",matched);
    pin.classList.toggle("search-dim",state.query.trim() && ids.length>0 && !matched);
    pin.classList.remove("active");
  });
  document.querySelectorAll(".legend-item").forEach(item=>{
    item.classList.toggle("search-match",idSet.has(item.dataset.id));
    item.classList.toggle("search-dim",state.query.trim() && ids.length>0 && !idSet.has(item.dataset.id));
  });
  if(ids.length===1) showFacilityDetail(ids[0]);
  focusMapOnFacilities(ids);
}
function startQuery(newQuery,{preservePendingFilter=false}={}){
  const oldQuery=state.query;
  const q=newQuery.trim();
  if(q!==oldQuery){
    const canKeep = preservePendingFilter && state.filterQuery==="__pending__";
    const currentFilterWasChosenForOldQuery = state.filterQuery && state.filterQuery!=="__pending__" && state.filterQuery===oldQuery;
    if(!canKeep && (oldQuery==="" || currentFilterWasChosenForOldQuery || state.activeFacility!=="all" || state.activeCategory!=="all")){
      resetScope();
    }
    if(canKeep) state.filterQuery=q;
  }
  state.query=q;
  state.showAll=false;
  els.clearBtn.hidden=!q;
  renderResults();
}

async function loadData(){
  const [facRes,storeRes] = await Promise.all([
    fetch(`data/facilities.json?v=${DATA_VERSION}`, {cache:"no-store"}),
    fetch(`data/stores.json?v=${DATA_VERSION}`, {cache:"no-store"})
  ]);
  if(!facRes.ok || !storeRes.ok) throw new Error("資料檔載入失敗");
  state.facilities=await facRes.json(); state.stores=await storeRes.json();

  // 只接受分享連結中的 q；每次重新進站都不沿用百貨／分類篩選。
  const params=new URLSearchParams(location.search);
  const q=params.get("q");
  state.activeFacility="all";
  state.activeCategory="all";
  state.filterQuery=null;
  if(q){ state.query=q; els.searchInput.value=q; els.clearBtn.hidden=false; }
  // 讀取一次後立刻清掉網址參數，重新整理會回到乾淨的重新搜尋狀態。
  if(location.search) history.replaceState(null,"",location.pathname + location.hash);

  initFilters(); initCategoryFilters(); renderPins(); renderMapLegend(); renderFacilityCards();
  const dates=state.stores.map(s=>s.verified).filter(Boolean).sort();
  const latest=dates.at(-1) || "";
  els.dataStatus.textContent=`目前收錄 ${state.stores.length.toLocaleString()} 筆店家／品牌${latest?` · 資料日期 ${latest}`:""}`;
  els.footerUpdated.textContent=latest?`Data: ${latest}`:"";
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
  b.textContent=label; b.dataset.id=id; b.addEventListener("click",()=>setFacility(id,true)); return b;
}
function initCategoryFilters(){
  els.categoryFilters.innerHTML="";
  for(const g of CATEGORY_GROUPS){
    const count=g.id==="all"?state.stores.length:state.stores.filter(s=>storeMatchesCategory(s,g.id)).length;
    const b=document.createElement("button"); b.type="button"; b.className="category-chip"+(state.activeCategory===g.id?" active":""); b.dataset.id=g.id;
    b.innerHTML=`<span class="category-icon">${g.icon}</span><span><b>${escapeHtml(g.label)}</b><small>${count.toLocaleString()} 間</small></span>`;
    b.addEventListener("click",()=>setCategory(g.id)); els.categoryFilters.append(b);
  }
}
function setFacility(id, showStores=false){
  state.activeFacility=id;
  if(showStores && !state.query) state.showAll=true;
  if(state.query) state.filterQuery=state.query; else if(id!=="all") state.filterQuery="__pending__";
  document.querySelectorAll(".filter-chip").forEach(b=>b.classList.toggle("active",b.dataset.id===id));
  document.querySelectorAll(".map-pin").forEach(b=>b.classList.toggle("active",b.dataset.id===id));
  document.querySelectorAll(".legend-item").forEach(b=>b.classList.toggle("active",b.dataset.id===id));
  if(id!=="all") showFacilityDetail(id);
  renderResults();
  if(state.query) setFilterOpen(false);
}
function setCategory(id){
  state.activeCategory=id;
  if(!state.query) state.showAll=true;
  if(state.query) state.filterQuery=state.query; else if(id!=="all") state.filterQuery="__pending__";
  document.querySelectorAll(".category-chip").forEach(b=>b.classList.toggle("active",b.dataset.id===id));
  renderResults();
  if(state.query) setFilterOpen(false);
}
function filteredStores(){
  let arr=state.stores;
  if(state.activeFacility!=="all") arr=arr.filter(s=>s.facility===state.activeFacility);
  if(state.activeCategory!=="all") arr=arr.filter(s=>storeMatchesCategory(s,state.activeCategory));
  if(state.query.trim()) return arr.map(s=>({s,score:scoreStore(s,state.query)})).filter(x=>x.score>0).sort((a,b)=>b.score-a.score || displayName(a.s).localeCompare(displayName(b.s),"zh-Hant")).map(x=>x.s);
  return state.showAll ? [...arr].sort((a,b)=> (a.facility+a.floor+displayName(a)).localeCompare(b.facility+b.floor+displayName(b),"zh-Hant")) : [];
}
function renderResults(){
  const results=filteredStores();
  const searching=!!state.query.trim();
  setSearchMode(searching);
  els.results.innerHTML="";
  const hasIntent=searching || state.showAll || state.activeFacility!=="all" || state.activeCategory!=="all";
  els.emptyState.classList.toggle("hidden",hasIntent && results.length>0);
  if(hasIntent && !results.length){
    els.emptyState.classList.remove("hidden");
    els.emptyState.innerHTML="<div class=\"empty-illustration\">🔍</div><strong>找不到符合店家。</strong><span>可改用英文／日文原名，或打開篩選後切回全部商場、全部分類。</span>";
  } else if(!hasIntent){
    els.emptyState.innerHTML="<div class=\"empty-illustration\">🛍️</div><strong>先輸入品牌名稱。</strong><span>中、英、日文皆可；也可以點分類或地圖上的百貨直接找。</span>";
  }
  els.resultCount.textContent=results.length;
  let title=state.query?`「${state.query}」搜尋結果`:"全部店家";
  if(!state.query && state.activeFacility!=="all") title=facilityById(state.activeFacility)?.name_zh || title;
  if(!state.query && state.activeCategory!=="all") title=CATEGORY_GROUPS.find(g=>g.id===state.activeCategory)?.label || title;
  els.resultsTitle.textContent=title;
  for(const store of results) els.results.append(renderStoreCard(store));
  updateSearchMap(results);
}
function renderStoreCard(s){
  const f=facilityById(s.facility)||{}; const g=groupForStore(s); const card=document.createElement("article"); card.className="result-card"; card.tabIndex=0;
  const aliases=altNames(s); const source=s.source_url || f.shop_url || f.official_url; const mapNo=mapIndexById(s.facility);
  card.innerHTML=`<div class="result-top"><div><div class="result-tags"><span class="category-pill">${g.icon} ${escapeHtml(g.label)}</span>${mapNo?`<span class="mapno-pill">地圖 ${mapNo} 號</span>`:""}${s.zone?`<span class="zone-pill">${escapeHtml(s.zone)}</span>`:""}</div><div class="result-name">${highlight(displayName(s),state.query)}</div>${aliases?`<div class="result-alt">${escapeHtml(aliases)}</div>`:""}</div><span class="floor-badge">${escapeHtml(s.floor||"樓層未標")}</span></div>
    <div class="route-summary">
      <div class="route-row"><span class="route-icon">🏬</span><div class="route-text"><strong>${escapeHtml(f.name_zh||s.facility)}</strong><small>${mapNo?`榮商圈地圖第 ${mapNo} 號標記`:""}</small></div></div>
      <div class="route-row"><span class="route-icon">🚇</span><div class="route-text"><strong>${escapeHtml(f.exit||"入口資料未標")}</strong><small>${escapeHtml(f.station||"")}</small></div></div>
    </div>
    <div class="route-line">${f.route?escapeHtml(f.route):""}</div>
    <div class="result-actions"><button type="button" data-map>🗺️ 看地圖</button><button type="button" data-share>🔗 分享這家</button>${source?`<a href="${escapeHtml(source)}" target="_blank" rel="noopener">官方來源 ↗</a>`:""}</div>`;
  const focus=()=>{showFacilityDetail(s.facility);highlightPin(s.facility);};
  card.addEventListener("click",e=>{if(e.target.closest("a,button"))return;focus();});
  card.querySelector("[data-map]")?.addEventListener("click",e=>{e.stopPropagation();focus();els.mapPanel.scrollIntoView({behavior:"smooth",block:"start"});showToast(mapNo?`已定位到地圖 ${mapNo} 號`:`已定位到地圖`);});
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
  els.selectedFacility.innerHTML=`<h3>${idx?`<span class="facility-index">${idx}</span>`:""}${escapeHtml(f.name_zh)}</h3><span class="exit">🚇 ${escapeHtml(f.exit)}</span><p>${escapeHtml(f.route)}</p><p class="muted">${idx?`地圖第 ${idx} 號標記 · `:""}${escapeHtml(f.station)}${f.address?` · ${escapeHtml(f.address)}`:""}</p>${f.note?`<p class="facility-note">${escapeHtml(f.note)}</p>`:""}${f.shop_url?`<p><a class="official-link" href="${escapeHtml(f.shop_url)}" target="_blank" rel="noopener">查看官方樓層／店鋪頁 ↗</a></p>`:""}`;
}
function renderFacilityCards(){
  els.facilityCards.innerHTML="";
  for(const f of state.facilities){
    const idx=mapIndexById(f.id);
    const c=document.createElement("article"); c.className="facility-card";
    const img=f.map_pin?`<div class="facility-thumb" role="img" aria-label="${escapeHtml(f.name_zh)}在榮商圈地圖上的位置" style="background-image:url(assets/sakae-map.png);background-position:${f.map_pin.x}% ${f.map_pin.y}%"><span class="thumb-pin">${idx || '●'}</span></div>`:`<div class="facility-thumb fallback">🏬</div>`;
    c.innerHTML=`${img}<div class="facility-card-body"><h3>${idx?`${idx}. `:""}${escapeHtml(f.name_zh)}</h3><div class="exit">🚇 ${escapeHtml(f.exit)}</div><p>${escapeHtml(f.route)}</p><button type="button">看這館店家 →</button></div>`;
    c.addEventListener("click",()=>{setFacility(f.id,true);els.searchSection.scrollIntoView({behavior:"smooth"});}); els.facilityCards.append(c);
  }
}
function syncUrl(){
  // 一般搜尋不寫回網址，避免重新整理或再次進站時卡在舊搜尋／舊篩選。
  if(location.search) history.replaceState(null,"",location.pathname + location.hash);
}
function setElderMode(enabled){
  document.body.classList.toggle("elder-mode",enabled); els.elderModeBtn.setAttribute("aria-pressed",String(enabled));
  els.elderModeBtn.textContent=enabled?"A− 一般字體":"A+ 大字模式"; localStorage.setItem("elderMode",enabled?"1":"0");
}
function bind(){
  Object.assign(els,{
    searchForm:$("#searchForm"),searchInput:$("#searchInput"),clearBtn:$("#clearBtn"),quickSearch:$("#quickSearch"),
    facilityFilters:$("#facilityFilters"),categoryFilters:$("#categoryFilters"),dataStatus:$("#dataStatus"),showAllBtn:$("#showAllBtn"),
    results:$("#results"),resultsTitle:$("#resultsTitle"),resultCount:$("#resultCount"),emptyState:$("#emptyState"),
    mapPanel:$("#mapPanel"),mapWrap:$("#mapWrap"),mapCanvas:$("#mapCanvas"),mapPins:$("#mapPins"),selectedFacility:$("#selectedFacility"),
    mapLegend:$("#mapLegend"),facilityCards:$("#facilityCards"),footerUpdated:$("#footerUpdated"),mapDialog:$("#mapDialog"),
    dialogMapPins:$("#dialogMapPins"),elderModeBtn:$("#elderModeBtn"),shareSiteBtn:$("#shareSiteBtn"),toast:$("#toast"),
    searchFilterBtn:$("#searchFilterBtn"),toolbar:document.querySelector(".toolbar")
  });
  els.searchForm.addEventListener("submit",e=>{ e.preventDefault(); els.searchInput.blur(); });
  els.searchInput.addEventListener("input",()=>startQuery(els.searchInput.value,{preservePendingFilter:state.filterQuery==="__pending__"}));
  els.clearBtn.addEventListener("click",()=>{
    els.searchInput.value=""; state.query=""; resetScope(); els.clearBtn.hidden=true; setSearchMode(false); renderResults(); els.searchInput.focus();
  });
  els.quickSearch.addEventListener("click",e=>{
    const b=e.target.closest("button[data-q]"); if(!b)return;
    resetScope(); els.searchInput.value=b.dataset.q; startQuery(b.dataset.q); els.searchInput.blur();
  });
  els.showAllBtn.addEventListener("click",()=>{
    state.query=""; els.searchInput.value=""; els.clearBtn.hidden=true; resetScope(); state.showAll=true; setSearchMode(false); renderResults();
  });
  els.searchFilterBtn?.addEventListener("click",()=>setFilterOpen(!state.filterOpen));
  $("#openMapBtn").addEventListener("click",()=>els.mapDialog.showModal());
  $("#closeMapBtn").addEventListener("click",()=>els.mapDialog.close());
  els.mapDialog.addEventListener("click",e=>{if(e.target===els.mapDialog)els.mapDialog.close();});
  els.elderModeBtn.addEventListener("click",()=>setElderMode(!document.body.classList.contains("elder-mode")));
  els.shareSiteBtn.addEventListener("click",()=>shareUrl("名古屋榮百貨品牌搜尋",location.href));
  window.addEventListener("resize",()=>{ if(state.query) focusMapOnFacilities(matchedFacilityIds(filteredStores())); });
  setElderMode(localStorage.getItem("elderMode")==="1");
  if(els.searchFilterBtn) els.searchFilterBtn.hidden=true;
}

document.addEventListener("DOMContentLoaded",async()=>{bind();try{await loadData();}catch(err){console.error(err);els.dataStatus.textContent="資料載入失敗：請確認 data/*.json 與 GitHub Pages 路徑。";}});
