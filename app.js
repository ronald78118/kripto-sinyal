{
'use strict';
const E = window.Engine;
const $ = s => document.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const ok = x => typeof x === 'number' && isFinite(x);

/* ---------- ayarlar ve kalıcı durum ---------- */
const DEF = {
  tf: '1h', sort: 'score', balance: 1000, riskPct: 1, feePct: 0.1, tpR: 2, shorts: false, autoMin: 2, notify: false,
  watch: ['BTCUSDT', 'ETHUSDT', 'SOLUSDT', 'BNBUSDT', 'XRPUSDT', 'DOGEUSDT', 'ADAUSDT', 'AVAXUSDT', 'LINKUSDT', 'SUIUSDT', 'TRXUSDT', 'DOTUSDT']
};
const store = {
  get(k, d) { try { const v = localStorage.getItem('ks.' + k); return v ? JSON.parse(v) : d; } catch { return d; } },
  set(k, v) { try { localStorage.setItem('ks.' + k, JSON.stringify(v)); } catch { } }
};
const S = {
  set: Object.assign({}, DEF, store.get('settings', {})),
  alerts: store.get('alerts', []), prev: store.get('prev', {}),
  res: {}, tick: {}, fund: {}, fng: null, glob: null, sentAt: 0,
  mode: 'connecting', base: null, sel: null, dtf: null, detail: null, mtf: {}, scanning: false, lastScan: 0
};
S.dtf = S.set.tf;
const save = () => store.set('settings', S.set);

const TFS = [['15m', '15dk'], ['1h', '1s'], ['4h', '4s'], ['1d', '1g']];
const HTF = { '15m': '1h', '1h': '4h', '4h': '1d', '1d': '1w' };
const TFNAME = { '15m': '15 dk', '1h': '1 saat', '4h': '4 saat', '1d': '1 gün', '1w': '1 hafta' };
const LIM = 1000, HLIM = 300; // liste, detay ve periyot tablosu aynı veriyle aynı puanı üretir
const TFMS = { '15m': 9e5, '1h': 36e5, '4h': 144e5, '1d': 864e5, '1w': 6048e5 };

/* ---------- biçimlendirme ---------- */
const nf = (x, d) => ok(x) ? x.toLocaleString('tr-TR', { minimumFractionDigits: d, maximumFractionDigits: d }) : '–';
const pxd = x => !ok(x) ? 2 : x >= 10 ? 2 : x >= 1 ? 4 : x >= 0.01 ? 5 : 8;
const px = x => nf(x, pxd(x));
const pct = (x, d = 2) => ok(x) ? (x > 0 ? '+' : '') + nf(x, d) + '%' : '–';
const big = x => !ok(x) ? '–' : x >= 1e12 ? nf(x / 1e12, 2) + ' T$' : x >= 1e9 ? nf(x / 1e9, 1) + ' Mr$' : x >= 1e6 ? nf(x / 1e6, 1) + ' M$' : nf(x, 0) + ' $';
const base = s => s.replace(/USDT$/, '');
const tdate = (t, tf) => new Date(t).toLocaleString('tr-TR', tf === '1d' || tf === '1w' ? { day: '2-digit', month: 'short', year: '2-digit' } : { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' });
const ago = t => { const s = Math.round((Date.now() - t) / 1000); return s < 60 ? s + ' sn önce' : s < 3600 ? Math.round(s / 60) + ' dk önce' : Math.round(s / 3600) + ' sa önce'; };

// light-dark() değişkenlerini canvas için gerçek renge çevir
const colCache = {};
const probe = document.createElement('i'); probe.style.display = 'none'; document.body.appendChild(probe);
const col = n => { if (!colCache[n]) { probe.style.color = `var(--${n})`; colCache[n] = getComputedStyle(probe).color; } return colCache[n]; };
const alpha = (c, a) => c.replace(/rgba?\(([^)]+)\)/, (m, v) => { const p = v.split(',').slice(0, 3); return `rgba(${p.join(',')},${a})`; });
const resetCols = () => { for (const k in colCache) delete colCache[k]; drawAll(); };
new MutationObserver(resetCols).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
matchMedia('(prefers-color-scheme: dark)').addEventListener?.('change', resetCols);

/* ---------- veri katmanı ---------- */
const BASES = ['https://data-api.binance.vision', 'https://api.binance.com', 'https://api1.binance.com', 'https://api-gcp.binance.com'];
async function getJSON(url, ms = 12000) {
  const ac = new AbortController(); const t = setTimeout(() => ac.abort(), ms);
  try { const r = await fetch(url, { signal: ac.signal, cache: 'no-store' }); if (!r.ok) throw new Error('HTTP ' + r.status); return await r.json(); }
  finally { clearTimeout(t); }
}
async function api(path) {
  if (S.mode === 'demo') throw new Error('demo');
  const order = S.base ? [S.base, ...BASES.filter(b => b !== S.base)] : BASES;
  let last;
  for (const b of order) {
    try { const j = await getJSON(b + path); if (S.base !== b) S.base = b; return j; }
    catch (e) { last = e; if (e.message && e.message.startsWith('HTTP 4')) throw e; }
  }
  throw last || new Error('bağlantı yok');
}
const kCache = {};
async function klines(sym, tf, limit) {
  const key = sym + '|' + tf + '|' + limit, c = kCache[key];
  if (c && Date.now() - c.at < 20000) return c.rows;
  const rows = S.mode === 'demo' ? demoRows(sym, tf, limit) : await api(`/api/v3/klines?symbol=${encodeURIComponent(sym)}&interval=${tf}&limit=${limit}`);
  kCache[key] = { at: Date.now(), rows };
  return rows;
}

// Önizleme verisi: borsaya ulaşılamazsa (ör. Claude önizlemesi) rastgele ama tutarlı örnek mumlar
const DEMO_PX = { BTC: 95000, ETH: 3400, SOL: 180, BNB: 650, XRP: 2.2, DOGE: 0.3, ADA: 0.8, AVAX: 35, LINK: 20, SUI: 3.5, TRX: 0.25, DOT: 6 };
function demoRows(sym, tf, limit) {
  let seed = [...(sym + tf)].reduce((a, c) => (a * 31 + c.charCodeAt(0)) % 2147483647, 7) || 1;
  const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  const step = TFMS[tf], end = Math.floor(Date.now() / step) * step;
  const vol = { '15m': 0.004, '1h': 0.008, '4h': 0.016, '1d': 0.035, '1w': 0.08 }[tf];
  let p = (DEMO_PX[base(sym)] || 10) * (0.7 + rnd() * 0.3), ph = rnd() * 6;
  const rows = [];
  for (let i = 0; i < limit; i++) {
    const t = end - (limit - 1 - i) * step, o = p;
    p = o * (1 + Math.sin(i / 70 + ph) * vol * 0.25 + (rnd() - 0.5) * vol * 2);
    const h = Math.max(o, p) * (1 + rnd() * vol * 0.6), l = Math.min(o, p) * (1 - rnd() * vol * 0.6);
    rows.push([t, o, h, l, p, 50 + rnd() * 500 * (1 + Math.abs(p - o) / o / vol), t + step - 1]);
  }
  return rows;
}

async function detectMode() {
  try { await api('/api/v3/ping'); S.mode = 'live'; }
  catch { S.mode = 'demo'; }
  status();
}
async function loadSentiment(force) {
  if (!force && Date.now() - S.sentAt < 10 * 60e3) return;
  S.sentAt = Date.now();
  if (S.mode === 'demo') { S.fng = { value: 34, cls: 'Korku', hist: Array.from({ length: 30 }, (_, i) => 30 + Math.round(20 * Math.sin(i / 4))) , demo: true }; return; }
  const jobs = [
    getJSON('https://api.alternative.me/fng/?limit=30').then(j => { const d = j.data || []; S.fng = { value: +d[0].value, cls: fngTr(+d[0].value), hist: d.map(x => +x.value).reverse(), t: +d[0].timestamp * 1000 }; }),
    getJSON('https://api.coingecko.com/api/v3/global').then(j => { const d = j.data; S.glob = { mcap: d.total_market_cap.usd, vol: d.total_volume.usd, chg: d.market_cap_change_percentage_24h_usd, btc: d.market_cap_percentage.btc, eth: d.market_cap_percentage.eth, coins: d.active_cryptocurrencies }; }),
    getJSON('https://fapi.binance.com/fapi/v1/premiumIndex').then(j => { S.fund = {}; for (const x of j) S.fund[x.symbol] = { rate: +x.lastFundingRate, mark: +x.markPrice, next: x.nextFundingTime }; })
  ];
  await Promise.allSettled(jobs);
}
const fngTr = v => v <= 24 ? 'Aşırı korku' : v <= 44 ? 'Korku' : v <= 55 ? 'Nötr' : v <= 75 ? 'Açgözlülük' : 'Aşırı açgözlülük';

async function tickers() {
  if (S.mode === 'demo') return;
  try {
    const j = await api('/api/v3/ticker/24hr?symbols=' + encodeURIComponent(JSON.stringify(S.set.watch)));
    for (const x of j) S.tick[x.symbol] = { c: +x.lastPrice, chg: +x.priceChangePercent, hi: +x.highPrice, lo: +x.lowPrice, qv: +x.quoteVolume, o: +x.openPrice };
  } catch { }
}

function analyzeRows(rows, hrows, tf, extra = {}) {
  const k = E.fromBinance(rows);
  let htf = null;
  if (hrows) { const HI = E.indicators(E.fromBinance(hrows)); htf = E.htfTrend(HI); }
  const ctx = { htf, htfName: TFNAME[HTF[tf]], fng: S.fng ? S.fng.value : null, funding: extra.funding };
  const A = E.analyze(k, { ctx, balance: S.set.balance, riskPct: S.set.riskPct, feePct: S.set.feePct, tpR: S.set.tpR, shorts: S.set.shorts });
  A.k = k; A.tf = tf;
  return A;
}

async function pool(items, n, fn) {
  let i = 0; const run = async () => { while (i < items.length) { const it = items[i++]; await fn(it); } };
  await Promise.all(Array.from({ length: Math.min(n, items.length) }, run));
}

/* ---------- tarama ---------- */
async function scan(force) {
  if (S.scanning) return;
  S.scanning = true; $('#refresh').classList.add('spin');
  if (S.mode === 'connecting' || (force && S.mode === 'demo')) await detectMode();
  await Promise.all([loadSentiment(force), tickers()]);
  const tf = S.set.tf, errs = [];
  await pool(S.set.watch.slice(), 4, async sym => {
    try {
      const [rows, hrows] = await Promise.all([klines(sym, tf, LIM), klines(sym, HTF[tf], HLIM)]);
      const A = analyzeRows(rows, hrows, tf, { funding: S.fund[sym]?.rate });
      const last = A.k.c[A.k.c.length - 1];
      S.res[sym] = { A, tf, at: Date.now(), close: last, chg: S.tick[sym]?.chg ?? (last / A.k.c[Math.max(0, A.k.c.length - 1 - Math.round(864e5 / TFMS[tf]))] - 1) * 100 };
      checkAlert(sym, A);
    } catch (e) { errs.push(base(sym)); S.res[sym] = { err: e.message, tf }; }
    renderList();
  });
  S.lastScan = Date.now(); S.scanning = false; $('#refresh').classList.remove('spin');
  $('#scanNote').textContent = (errs.length ? `Alınamayan: ${errs.join(', ')}. ` : '') + `Sinyaller ${TFNAME[tf]} grafikte kapanmış mumlara göre hesaplanır; açık mum sinyali değiştirmez.`;
  status(); renderList();
  if (S.view === 'market') renderMarket();
  if (S.sel && (S.view === 'coin' || wide())) loadDetail(S.sel, true);
}

function checkAlert(sym, A) {
  if (!A.label) return;
  const fam = A.label.side > 0 ? 'al' : A.label.side < 0 ? 'sat' : 'bekle';
  const key = sym + '|' + A.tf, prev = S.prev[key];
  S.prev[key] = fam; store.set('prev', S.prev);
  if (prev && prev !== fam && fam !== 'bekle' && S.mode === 'live') {
    const a = { t: Date.now(), sym, tf: A.tf, text: A.label.text, score: A.last.score, price: A.k.c[A.k.c.length - 1] };
    S.alerts.unshift(a); S.alerts = S.alerts.slice(0, 100); store.set('alerts', S.alerts);
    notify(`${base(sym)}: ${a.text} (${TFNAME[a.tf]})`, `Puan ${a.score > 0 ? '+' : ''}${a.score} · fiyat ${px(a.price)} USDT`);
  }
}
async function notify(title, body) {
  try { navigator.vibrate?.([80, 40, 80]); } catch { }
  if (!S.set.notify || !('Notification' in window) || Notification.permission !== 'granted') return;
  try { const reg = await navigator.serviceWorker?.getRegistration(); if (reg) return reg.showNotification(title, { body, icon: 'icon-192.png', tag: title }); } catch { }
  try { new Notification(title, { body }); } catch { }
}

/* ---------- canlı fiyat (websocket) ---------- */
let ws, wsTimer;
function connectWS() {
  try { ws?.close(); } catch { }
  if (S.mode !== 'live' || !('WebSocket' in window)) return;
  const streams = S.set.watch.map(s => s.toLowerCase() + '@miniTicker').join('/');
  try { ws = new WebSocket('wss://data-stream.binance.vision/stream?streams=' + streams); } catch { return; }
  ws.onmessage = ev => {
    try { const d = JSON.parse(ev.data).data; const t = S.tick[d.s] || (S.tick[d.s] = {}); t.c = +d.c; t.o = +d.o; t.chg = (+d.c / +d.o - 1) * 100; t.hi = +d.h; t.lo = +d.l; t.qv = +d.q; livePaint(); } catch { }
  };
  ws.onclose = () => { clearTimeout(wsTimer); wsTimer = setTimeout(connectWS, 5000); };
}
let paintQ = false;
function livePaint() {
  if (paintQ) return; paintQ = true;
  requestAnimationFrame(() => {
    paintQ = false;
    for (const el of document.querySelectorAll('[data-live]')) {
      const t = S.tick[el.dataset.live]; if (!t) continue;
      if (el.dataset.k === 'px') el.textContent = px(t.c);
      else { el.textContent = pct(t.chg); el.className = 'num ' + (t.chg >= 0 ? 'up' : 'dn'); }
    }
  });
}

/* ---------- görünümler ---------- */
const ICONS = {
  list: '<path d="M4 7h10M4 12h16M4 17h7"/><circle cx="18" cy="7" r="2"/>',
  coin: '<path d="M4 19V5"/><path d="M4 19h16"/><path d="M8 15l4-5 3 3 5-6"/>',
  market: '<circle cx="12" cy="13" r="8"/><path d="M12 13l4-4"/><path d="M12 3v2"/>',
  settings: '<circle cx="12" cy="12" r="3"/><path d="M19 12a7 7 0 0 0-.1-1.2l2-1.6-2-3.4-2.4 1a7 7 0 0 0-2-1.2L14 3h-4l-.5 2.6a7 7 0 0 0-2 1.2l-2.4-1-2 3.4 2 1.6a7 7 0 0 0 0 2.4l-2 1.6 2 3.4 2.4-1a7 7 0 0 0 2 1.2L10 21h4l.5-2.6a7 7 0 0 0 2-1.2l2.4 1 2-3.4-2-1.6c.1-.4.1-.8.1-1.2z"/>'
};
const TABS = [['sinyaller', 'list', 'Sinyaller'], ['coin', 'coin', 'Grafik'], ['piyasa', 'market', 'Piyasa'], ['ayarlar', 'settings', 'Ayarlar']];
function tabsHtml() {
  return TABS.map(([h, ic, t]) => `<button class="tab" data-go="${h}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[ic]}</svg>${t}</button>`).join('');
}
$('#tabsTop').innerHTML = tabsHtml(); $('#tabsBottom').innerHTML = tabsHtml();
const wide = () => matchMedia('(min-width:900px)').matches;

function route() {
  const h = (location.hash || '#sinyaller').slice(1);
  let view = 'list';
  if (h.startsWith('coin-')) { view = 'coin'; const s = h.slice(5).toUpperCase(); if (s !== S.sel) { S.sel = s; loadDetail(s); } }
  else if (h === 'coin') { view = 'coin'; if (!S.sel) S.sel = S.set.watch[0]; loadDetail(S.sel); }
  else if (h === 'piyasa') view = 'market';
  else if (h === 'ayarlar') view = 'settings';
  S.view = view;
  $('#split').style.display = view === 'list' || view === 'coin' ? '' : 'none';
  $('#vList').classList.toggle('on', view === 'list');
  $('#vDetail').classList.toggle('on', view === 'coin');
  $('#vMarket').classList.toggle('on', view === 'market');
  $('#vSettings').classList.toggle('on', view === 'settings');
  const cur = view === 'list' ? 'sinyaller' : view === 'coin' ? (wide() ? 'sinyaller' : 'coin') : view === 'market' ? 'piyasa' : 'ayarlar';
  for (const b of document.querySelectorAll('.tab')) b.toggleAttribute('aria-current', b.dataset.go === cur), b.dataset.go === cur && b.setAttribute('aria-current', 'page');
  if (view === 'market') renderMarket();
  if (view === 'settings') renderSettings();
  if (view === 'list' && wide() && !S.sel && S.set.watch.length) { S.sel = S.set.watch[0]; loadDetail(S.sel); }
  if (view === 'coin' || view === 'list') requestAnimationFrame(drawAll);
  if (!wide()) window.scrollTo(0, 0);
}
addEventListener('hashchange', route);
document.addEventListener('click', e => {
  const g = e.target.closest('[data-go]');
  if (g) { const v = g.dataset.go; location.hash = v === 'coin' && S.sel ? 'coin-' + S.sel.toLowerCase() : v; }
});

function status() {
  const d = $('#dot'), t = $('#stTxt');
  d.className = 'dot ' + (S.mode === 'live' ? 'live' : S.mode === 'demo' ? 'demo' : '');
  t.textContent = S.mode === 'live' ? (S.lastScan ? 'Canlı · ' + ago(S.lastScan) : 'Canlı') : S.mode === 'demo' ? 'Önizleme verisi' : 'Bağlanıyor…';
  $('#banner').innerHTML = S.mode === 'demo' ? `<div class="banner"><b>Önizleme modu.</b> Bu ortam borsaya bağlanamıyor; fiyatlar ve sinyaller <b>rastgele üretilmiş örnek veridir</b>, gerçek piyasayı göstermez. Uygulamayı kendi tarayıcında açtığında canlı Binance verisi kullanılır. <button class="btn" data-retry style="min-height:36px;margin-left:6px">Tekrar dene</button></div>` : '';
}
document.addEventListener('click', e => { if (e.target.closest('[data-retry]')) { S.mode = 'connecting'; scan(true).then(connectWS); } });

/* liste */
function tfChips(cur, attr) { return TFS.map(([v, t]) => `<button class="chip" ${attr}="${v}" aria-pressed="${v === cur}">${t}</button>`).join(''); }
function miniScale(score) {
  const p = (score + 100) / 2;
  return `<div class="mini" aria-hidden="true"><div class="trk"></div>${[20, 35, 65, 80].map(x => `<i class="tick" style="left:${x}%"></i>`).join('')}<i class="ptr" style="left:${p}%"></i></div>`;
}
function renderList() {
  $('#tfChips').innerHTML = tfChips(S.set.tf, 'data-tf');
  $('#sort').value = S.set.sort;
  const items = S.set.watch.map(s => ({ s, r: S.res[s] && S.res[s].tf === S.set.tf ? S.res[s] : null }));
  const sc = x => x.r?.A?.last ? x.r.A.last.score : -999;
  const ch = x => S.tick[x.s]?.chg ?? x.r?.chg ?? -999;
  const so = S.set.sort;
  items.sort((a, b) => so === 'score' ? sc(b) - sc(a) : so === '-score' ? (sc(a) === -999 ? 1 : sc(b) === -999 ? -1 : sc(a) - sc(b)) : so === 'chg' ? ch(b) - ch(a) : a.s.localeCompare(b.s));
  if (!S.set.watch.length) { $('#list').innerHTML = '<div class="panel empty">Takip listen boş. Ayarlar sekmesinden coin ekle.</div>'; return; }
  $('#list').innerHTML = items.map(({ s, r }) => {
    if (!r) return `<div class="skel" aria-label="${esc(base(s))} yükleniyor"></div>`;
    if (r.err) return `<div class="row"><span class="sym">${esc(base(s))}</span><span class="err">Veri alınamadı (${esc(r.err)})</span><span></span></div>`;
    const A = r.A, L = A.label, t = S.tick[s], price = t?.c ?? r.close, chg = t?.chg ?? r.chg;
    return `<button class="row${S.sel === s && wide() ? ' sel' : ''}" data-coin="${esc(s)}">
      <span><span class="sym">${esc(base(s))}</span> <span class="small">/USDT</span><br><span class="px num" data-live="${esc(s)}" data-k="px">${px(price)}</span></span>
      <span class="num ${chg >= 0 ? 'up' : 'dn'}" data-live="${esc(s)}" data-k="chg">${pct(chg)}</span>
      <span class="pill p-${L.key}">${L.text} <span class="num">${A.last.score > 0 ? '+' : ''}${A.last.score}</span></span>
      <span class="scale">${miniScale(A.last.score)}</span></button>`;
  }).join('');
}
document.addEventListener('click', e => {
  const r = e.target.closest('[data-coin]'); if (r) { location.hash = 'coin-' + r.dataset.coin.toLowerCase(); }
  const tf = e.target.closest('[data-tf]'); if (tf) { S.set.tf = tf.dataset.tf; S.dtf = S.set.tf; save(); renderList(); scan(); }
  const dt = e.target.closest('[data-dtf]'); if (dt) { S.dtf = dt.dataset.dtf; loadDetail(S.sel); }
});
$('#sort').addEventListener('change', e => { S.set.sort = e.target.value; save(); renderList(); });
$('#refresh').addEventListener('click', () => { for (const k in kCache) delete kCache[k]; scan(true); });

/* ---------- detay ---------- */
let detailReq = 0;
async function loadDetail(sym, quiet) {
  if (!sym) return;
  const req = ++detailReq, tf = S.dtf;
  if (!quiet || !S.detail || S.detail.sym !== sym) $('#detail').innerHTML = `<div class="skel" style="height:140px"></div><div class="skel" style="height:360px;margin-top:12px"></div>`;
  try {
    const [rows, hrows] = await Promise.all([klines(sym, tf, LIM), klines(sym, HTF[tf], HLIM)]);
    if (req !== detailReq) return;
    const A = analyzeRows(rows, hrows, tf, { funding: S.fund[sym]?.rate });
    const keep = S.detail && S.detail.sym === sym && S.detail.tf === tf ? S.detail.view : null;
    S.detail = { sym, tf, A, view: keep || { n: Math.min(wide() ? 140 : 80, A.k.c.length), end: A.k.c.length }, hover: null };
    renderDetail();
    loadMtf(sym, req);
  } catch (e) {
    if (req === detailReq) $('#detail').innerHTML = `<div class="panel"><p class="err">${esc(base(sym))} için veri alınamadı: ${esc(e.message)}</p><button class="btn" onclick="location.reload()">Yeniden yükle</button></div>`;
  }
  if (wide()) renderList();
}
async function loadMtf(sym, req) {
  const out = {};
  if (S.detail && S.detail.sym === sym) out[S.detail.tf] = S.detail.A;
  await pool(TFS.map(x => x[0]).filter(tf => !out[tf]), 2, async tf => {
    try {
      const [rows, hrows] = await Promise.all([klines(sym, tf, LIM), klines(sym, HTF[tf], HLIM)]);
      out[tf] = analyzeRows(rows, hrows, tf, { funding: S.fund[sym]?.rate });
    } catch { }
  });
  if (req !== detailReq) return;
  S.mtf = { sym, out };
  const el = $('#mtf'); if (el) el.innerHTML = mtfHtml();
}
function mtfHtml() {
  const o = S.mtf.out || {};
  const rows = TFS.map(([tf, t]) => {
    const A = o[tf]; if (!A || !A.last) return `<tr><td>${TFNAME[tf]}</td><td colspan="3" class="small">yükleniyor…</td></tr>`;
    const tv = A.last.factors.filter(f => f.group === 'Trend').reduce((s, f) => s + f.vote * f.weight, 0) / A.last.factors.filter(f => f.group === 'Trend').reduce((s, f) => s + f.weight, 0);
    return `<tr><td>${TFNAME[tf]}</td><td><span class="pill p-${A.label.key}">${A.label.text}</span></td><td class="r num">${A.last.score > 0 ? '+' : ''}${A.last.score}</td><td class="r">${tv > 0.3 ? '<span class="up">Yukarı</span>' : tv < -0.3 ? '<span class="dn">Aşağı</span>' : 'Kararsız'}</td></tr>`;
  }).join('');
  const sides = TFS.map(([tf]) => o[tf]?.label?.side).filter(x => x !== undefined);
  const allUp = sides.length === 4 && sides.every(x => x > 0), allDn = sides.length === 4 && sides.every(x => x < 0);
  return `<table><thead><tr><th>Periyot</th><th>Sinyal</th><th class="r">Puan</th><th class="r">Trend</th></tr></thead><tbody>${rows}</tbody></table>
    <p class="note">${allUp ? 'Tüm periyotlar yükselişte hemfikir: en güvenilir durum.' : allDn ? 'Tüm periyotlar düşüşte hemfikir.' : 'Periyotlar ayrışıyor: üst periyodun yönüne karşı işlem daha risklidir.'}</p>`;
}

function renderDetail() {
  const D = S.detail; if (!D) return;
  const { A, sym, tf } = D, L = A.label, last = A.last, P = A.plan, bt = A.bt;
  const t = S.tick[sym], price = t?.c ?? A.k.c[A.k.c.length - 1], chg = t?.chg ?? S.res[sym]?.chg;
  const F = last.factors, bull = F.filter(f => f.vote > 0.15).length, bear = F.filter(f => f.vote < -0.15).length;
  const regimeTxt = { trend: 'Trend piyasası', yatay: 'Yatay piyasa', 'geçiş': 'Geçiş dönemi' }[last.regime];
  const fr = S.fund[sym]?.rate;
  $('#detail').innerHTML = `
  <div class="dhead">
    <button class="ib back" data-go="sinyaller" aria-label="Listeye dön"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M15 6l-6 6 6 6"/></svg></button>
    <h2 class="name">${esc(base(sym))}<span class="sub" style="font-size:18px;font-weight:500"> /USDT</span></h2>
    <span class="price num" data-live="${esc(sym)}" data-k="px">${px(price)}</span>
    <span class="num ${(chg ?? 0) >= 0 ? 'up' : 'dn'}" data-live="${esc(sym)}" data-k="chg">${pct(chg)}</span>
    <span style="flex:1"></span>
    <div class="chips" role="group" aria-label="Zaman dilimi">${tfChips(tf, 'data-dtf')}</div>
  </div>
  <div class="panel">
    <div class="meter fig" id="meter"><svg id="meterSvg" role="img" aria-label="Sinyal skalası: puan ${last.score}"></svg></div>
    <div class="verdict"><span class="big" style="color:var(--${L.side > 0 ? 'buy' : L.side < 0 ? 'sell' : 'hold'})">${L.text}</span>
      <span class="sub num">Puan ${last.score > 0 ? '+' : ''}${last.score} / 100 · uyum %${last.agreement} · ${regimeTxt} (ADX ${nf(last.adx, 0)})</span></div>
    <p style="margin:8px 0 0">${TFNAME[tf]} grafikte ${F.length} etkenden <b class="up">${bull}</b> tanesi yükselişi, <b class="dn">${bear}</b> tanesi düşüşü destekliyor. ${last.regime === 'trend' ? 'Trend güçlü olduğu için trend göstergeleri daha ağır sayıldı.' : last.regime === 'yatay' ? 'Piyasa yatay olduğu için aşırı alım/satım göstergeleri daha ağır sayıldı.' : ''} Son kapanan mum: ${tdate(A.k.t[A.k.t.length - 1], tf)}.</p>
  </div>
  <div class="grid2">
    <div class="panel"><h2>${P ? (P.side > 0 ? 'Alım planı (long)' : 'Satış planı (short / çıkış)') : 'İşlem planı'}</h2>${planHtml(P, price)}</div>
    <div class="panel"><h2>Zaman dilimleri</h2><div id="mtf">${S.mtf.sym === sym ? mtfHtml() : '<p class="small">Hesaplanıyor…</p>'}</div>
      ${ok(fr) ? `<p class="note">Vadeli fonlama oranı: <b class="num">${nf(fr * 100, 4)}%</b> (8 saatlik)</p>` : ''}</div>
  </div>
  <div class="panel">
    <div class="bar" style="margin-bottom:6px"><h2 style="margin:0">Grafik</h2><span class="grow"></span>
      <button class="ib" data-zoom="-1" aria-label="Uzaklaş">−</button><button class="ib" data-zoom="1" aria-label="Yakınlaş">+</button><button class="ib" data-zoom="0" aria-label="Sıfırla" title="Son mumlara dön">⟲</button></div>
    <div class="chart" id="chart"><canvas id="cv"></canvas><div class="tip" id="tip"></div></div>
    <div class="legend"><span><i style="background:var(--ink)"></i>EMA20</span><span><i style="background:var(--ptr)"></i>EMA50</span><span><i style="background:var(--mute)"></i>EMA200</span><span><i style="background:color-mix(in srgb,var(--mute) 35%,transparent);height:8px"></i>Bollinger</span><span>▲▼ geçmiş test işlemleri</span><span>Alt paneller: RSI, MACD</span></div>
  </div>
  <div class="panel"><h2>Sinyali oluşturan etkenler</h2><div class="scroll"><table>
    <thead><tr><th>Etken</th><th class="hide-s">Açıklama</th><th class="r">Oy</th><th class="r">Ağırlık</th></tr></thead>
    <tbody>${F.map(f => `<tr><td><b>${esc(f.name)}</b><div class="small">${f.group}</div><div class="small" style="display:none" data-mobile>${esc(f.text)}</div></td><td class="hide-s">${esc(f.text)}</td><td class="r">${voteBar(f.vote)}<div class="num small">${f.vote > 0 ? '+' : ''}${nf(f.vote, 2)}</div></td><td class="r num">${nf(f.weight, 2)}</td></tr>`).join('')}</tbody></table></div>
    <p class="note">Puan = Σ(oy × ağırlık) ÷ Σ ağırlık × 100. Ağırlıklar piyasa rejimine göre (ADX) ayarlanır. Eşikler: ±30 al/sat, ±60 güçlü.</p></div>
  <div class="panel"><h2>Geriye dönük test: bu kurallar ${esc(base(sym))} ${TFNAME[tf]} grafikte geçmişte ne yapardı?</h2>${btHtml(bt, A)}</div>
  <p class="note">Bu uygulama yatırım tavsiyesi değildir. Sinyaller teknik göstergelerin istatistiksel özetidir; geçmiş performans geleceği garanti etmez. Kaybetmeyi göze alamayacağın parayla işlem yapma.</p>`;
  if (!wide()) for (const el of document.querySelectorAll('[data-mobile]')) if (matchMedia('(max-width:600px)').matches) el.style.display = 'block';
  setupChart();
  drawAll();
}
function voteBar(v) {
  const w = Math.abs(v) * 50, c = v > 0 ? 'var(--buy)' : 'var(--sell)';
  return `<div class="vote" style="margin-left:auto"><span style="background:${c};width:${w}%;${v > 0 ? 'left:50%' : 'right:50%'}"></span></div>`;
}
function planHtml(P, price) {
  if (!P) return `<p>Net bir sinyal yok. Beklemek de bir pozisyondur: puan ±30'u geçince burada giriş, stop ve hedefler oluşur.</p>`;
  const s = P.side, rows = [
    ['Giriş (son kapanış)', px(P.entry)],
    ['Zarar durdur (stop)', `${px(P.stop)} <span class="dn">(${pct((P.stop / P.entry - 1) * 100)})</span>`],
    ...P.tps.map((t, i) => [`Hedef ${i + 1} (${nf(t.R, 1)}R)`, `${px(t.price)} <span class="up">(${pct((t.price / P.entry - 1) * 100)})</span>`]),
    ['ATR (oynaklık)', `${px(P.atr)} (${nf(P.atrPct, 2)}%)`]
  ];
  if (P.level !== null) rows.push([s > 0 ? 'En yakın direnç' : 'En yakın destek', `${px(P.level)} (${nf(P.levelR, 1)}R)`]);
  const warn = P.level !== null && P.levelR < 1.5 ? `<p class="note" style="color:var(--warn)">Dikkat: ${s > 0 ? 'direnç' : 'destek'} 1,5R'den yakın; hedefe ulaşmadan tepki gelebilir.</p>` : '';
  return `<dl class="kv">${rows.map(r => `<dt>${r[0]}</dt><dd class="num">${r[1]}</dd>`).join('')}</dl>
    <h3 style="margin-top:14px">Pozisyon büyüklüğü</h3>
    <dl class="kv"><dt>Bakiye · işlem başı risk</dt><dd class="num">${nf(S.set.balance, 0)} USDT · %${nf(S.set.riskPct, 1)}</dd>
    <dt>Stop olursa kayıp</dt><dd class="num dn">−${nf(P.riskAmt, 2)} USDT</dd>
    <dt>Alınacak miktar</dt><dd class="num">${nf(P.qty, P.qty >= 100 ? 1 : 5)} ${esc(base(S.detail.sym))}</dd>
    <dt>Pozisyon değeri</dt><dd class="num">${nf(P.notional, 2)} USDT</dd></dl>
    ${P.leverage > 1 ? `<p class="note" style="color:var(--warn)">Bu boyut bakiyenin ${nf(P.leverage, 1)} katı; kaldıraçsız işlemde miktarı bakiyeyle sınırla (gerçek risk o zaman daha düşük olur).</p>` : ''}
    ${s < 0 ? '<p class="note">Spot cüzdanda short açılamaz; sat sinyali spotta "elindekini azalt / alma" anlamına gelir.</p>' : ''}${warn}`;
}
function btHtml(b, A) {
  if (!b.count) return '<p>Bu dönemde kurallar hiç işlem üretmedi.</p>';
  const pf = b.profitFactor === Infinity ? '∞' : nf(b.profitFactor, 2);
  const good = b.profitFactor > 1.2 && b.totalRet > 0, beat = b.totalRet > b.buyHold;
  const st = [['İşlem sayısı', b.count], ['Kazanma oranı', '%' + nf(b.winRate, 0)], ['Ortalama sonuç', nf(b.avgR, 2) + 'R'], ['Kâr faktörü', pf],
    ['Toplam getiri', pct(b.totalRet, 1)], ['Al ve tut', pct(b.buyHold, 1)], ['En büyük düşüş', '−%' + nf(b.maxDD, 1)], ['Ort. süre', nf(b.avgBars, 0) + ' mum']];
  const from = tdate(A.k.t[b.startIndex], A.tf);
  return `<div class="stats">${st.map(x => `<div class="stat"><b class="num">${x[1]}</b><span>${x[0]}</span></div>`).join('')}</div>
    <div class="eq fig" id="eq"><svg id="eqSvg" role="img" aria-label="Strateji ve al-tut karşılaştırması"></svg></div>
    <p class="note"><b style="color:var(--${good ? 'buy' : 'sell'})">${good ? 'Kurallar bu coin ve periyotta geçmişte kârlı çalışmış' : 'Kurallar bu coin ve periyotta geçmişte zayıf kalmış'}${beat ? ', al-tut stratejisini geçmiş.' : ', al-tut stratejisinin gerisinde kalmış.'}</b>
    ${from} tarihinden beri; ${S.set.shorts ? 'long ve short' : 'yalnız long'}, sinyalden sonraki mumun açılışında giriş, ATR tabanlı stop, ${nf(S.set.tpR, 1)}R hedef, işlem başı %${nf(S.set.feePct, 2)} komisyon ve %0,05 kayma dahil. Üst periyot ve duyarlılık etkenleri geçmiş için bilinmediğinden testte yok. ${b.count < 15 ? 'İşlem sayısı az; sonuç istatistiksel olarak zayıf.' : ''}</p>
    <details><summary>Son işlemler</summary><div class="scroll"><table><thead><tr><th>Yön</th><th>Giriş</th><th class="r">Fiyat</th><th class="r">Sonuç</th><th class="hide-s">Çıkış nedeni</th></tr></thead><tbody>
    ${b.trades.slice(-12).reverse().map(t => `<tr><td>${t.side > 0 ? 'Long' : 'Short'}</td><td class="num">${tdate(A.k.t[t.iIn], A.tf)}</td><td class="r num">${px(t.entry)}</td><td class="r num ${t.ret > 0 ? 'up' : 'dn'}">${pct(t.ret * 100, 1)}</td><td class="hide-s">${t.why}</td></tr>`).join('')}</tbody></table></div></details>`;
}

/* ---------- çizimler ---------- */
function drawAll() { drawMeter(); drawChart(); drawEq(); drawFng(); }
const roMeter = new ResizeObserver(() => drawAll());
function drawMeter() {
  const s = $('#meterSvg'); if (!s || !S.detail) return;
  const W = s.clientWidth, H = s.clientHeight; if (!W) return;
  const A = S.detail.A, sc = A.last.score, m = 18, y = H * 0.5, x = v => m + (v + 100) / 200 * (W - 2 * m);
  const zones = [[-100, -60, 'sell', 'Güçlü sat'], [-60, -30, 'sell', 'Sat'], [-30, 30, 'hold', 'Bekle'], [30, 60, 'buy', 'Al'], [60, 100, 'buy', 'Güçlü al']];
  const small = W < 520;
  let g = zones.map(([a, b, c, t], i) => `<rect x="${x(a) + 1}" y="${y - 10}" width="${x(b) - x(a) - 2}" height="20" rx="4" fill="var(--${c})" opacity="${c === 'hold' ? 0.25 : i === 0 || i === 4 ? 0.9 : 0.45}"/>
    <text x="${(x(a) + x(b)) / 2}" y="${y + 34}" text-anchor="middle" font-size="13" fill="var(--mute)">${small && t.startsWith('Güçlü') ? 'Güçlü' : t}</text>`).join('');
  for (let v = -100; v <= 100; v += 10) g += `<line x1="${x(v)}" x2="${x(v)}" y1="${y - 18}" y2="${y - (v % 50 ? 13 : 22)}" stroke="var(--mute)" stroke-width="1"/>`;
  if (!small) for (const v of [-100, -50, 0, 50, 100]) g += `<text x="${x(v)}" y="${y - 27}" text-anchor="middle" font-size="12" fill="var(--mute)" class="num">${v > 0 ? '+' + v : v}</text>`;
  // son 8 mumun puan izi
  const tr = A.scores.slice(-9, -1).filter(Boolean);
  tr.forEach((p, i) => { g += `<circle cx="${x(p.score)}" cy="${y}" r="3" fill="var(--ink)" opacity="${0.15 + i * 0.07}"/>`; });
  const px0 = x(sc);
  g += `<g><line x1="${px0}" x2="${px0}" y1="${y - 26}" y2="${y + 16}" stroke="var(--ptr)" stroke-width="4" stroke-linecap="round"/><path d="M${px0 - 9} ${y - 36} L${px0 + 9} ${y - 36} L${px0} ${y - 24}Z" fill="var(--ptr)"/></g>`;
  g += `<text x="${Math.min(Math.max(px0, 40), W - 40)}" y="${y - 44}" text-anchor="middle" font-size="18" font-weight="700" fill="var(--ink)" class="num">${sc > 0 ? '+' : ''}${sc}</text>`;
  s.innerHTML = g;
}

let cvState = null;
function setupChart() {
  const box = $('#chart'), cv = $('#cv'); if (!box) return;
  roMeter.disconnect(); roMeter.observe(box); const m = $('#meter'); if (m) roMeter.observe(m); const q = $('#eq'); if (q) roMeter.observe(q);
  let drag = null;
  cv.onpointerdown = e => { drag = { x: e.clientX, end: S.detail.view.end, moved: false }; cv.setPointerCapture(e.pointerId); };
  cv.onpointermove = e => {
    const r = cv.getBoundingClientRect(), V = S.detail.view;
    if (drag) {
      const dx = e.clientX - drag.x; if (Math.abs(dx) > 4) drag.moved = true;
      const cw = (r.width - axisW(r.width)) / V.n;
      V.end = Math.round(Math.min(S.detail.A.k.c.length, Math.max(V.n, drag.end - dx / cw)));
    }
    S.detail.hover = e.clientX - r.left; drawChart();
  };
  cv.onpointerup = cv.onpointercancel = () => { drag = null; };
  cv.onpointerleave = () => { S.detail.hover = null; drawChart(); };
  cv.onwheel = e => { e.preventDefault(); zoom(e.deltaY < 0 ? 1 : -1); };
}
function zoom(d) {
  const V = S.detail.view, len = S.detail.A.k.c.length;
  if (d === 0) { V.end = len; V.n = Math.min(wide() ? 140 : 80, len); }
  else V.n = Math.round(Math.min(len, Math.max(30, V.n * (d > 0 ? 0.8 : 1.25))));
  V.end = Math.max(V.n, Math.min(len, V.end)); drawChart();
}
document.addEventListener('click', e => { const z = e.target.closest('[data-zoom]'); if (z && S.detail) zoom(+z.dataset.zoom); });
const axisW = W => W < 520 ? 58 : 72;

function drawChart() {
  const cv = $('#cv'); if (!cv || !S.detail) return;
  const W = cv.clientWidth, H = cv.clientHeight; if (!W) return;
  const dpr = devicePixelRatio || 1; cv.width = W * dpr; cv.height = H * dpr;
  const g = cv.getContext('2d'); g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H);
  const { A, view: V, tf } = S.detail, I = A.I, K = A.k, aw = axisW(W), cw = (W - aw) / V.n, i0 = V.end - V.n;
  const C = { buy: col('buy'), sell: col('sell'), ink: col('ink'), mute: col('mute'), line: col('line'), ptr: col('ptr'), panel: col('panel') };
  const P1 = [0, H * 0.6], P2 = [H * 0.63, H * 0.8], P3 = [H * 0.83, H];
  const xi = i => (i - i0 + 0.5) * cw;
  // ana panel ölçeği
  let lo = Infinity, hi = -Infinity;
  for (let i = i0; i < V.end; i++) { lo = Math.min(lo, K.l[i], ok(I.bb.lo[i]) ? I.bb.lo[i] : Infinity); hi = Math.max(hi, K.h[i], ok(I.bb.up[i]) ? I.bb.up[i] : -Infinity); }
  const pad = (hi - lo) * 0.06; lo -= pad; hi += pad;
  const y1 = p => P1[0] + 8 + (hi - p) / (hi - lo) * (P1[1] - P1[0] - 16);
  g.font = '12px Geist, system-ui, sans-serif'; g.textBaseline = 'middle';
  // ızgara ve fiyat ekseni
  const stepRaw = (hi - lo) / 5, mag = 10 ** Math.floor(Math.log10(stepRaw)), step = [1, 2, 2.5, 5, 10].map(m => m * mag).find(s => s >= stepRaw);
  g.strokeStyle = C.line; g.lineWidth = 1; g.fillStyle = C.mute;
  for (let p = Math.ceil(lo / step) * step; p < hi; p += step) { const y = Math.round(y1(p)) + 0.5; g.beginPath(); g.moveTo(0, y); g.lineTo(W - aw, y); g.stroke(); g.fillText(px(p), W - aw + 6, y); }
  // hacim
  let vmax = 0; for (let i = i0; i < V.end; i++) vmax = Math.max(vmax, K.v[i]);
  for (let i = i0; i < V.end; i++) { const h = K.v[i] / vmax * (P1[1] - P1[0]) * 0.18; g.fillStyle = alpha(K.c[i] >= K.o[i] ? C.buy : C.sell, 0.18); g.fillRect(xi(i) - cw * 0.35, P1[1] - h, cw * 0.7, h); }
  // Bollinger dolgu
  g.beginPath(); let st = false;
  for (let i = i0; i < V.end; i++) if (ok(I.bb.up[i])) { st ? g.lineTo(xi(i), y1(I.bb.up[i])) : g.moveTo(xi(i), y1(I.bb.up[i])); st = true; }
  for (let i = V.end - 1; i >= i0; i--) if (ok(I.bb.lo[i])) g.lineTo(xi(i), y1(I.bb.lo[i]));
  g.fillStyle = alpha(C.mute, 0.1); g.fill();
  const line = (arr, c, w, y, dash) => { g.beginPath(); g.strokeStyle = c; g.lineWidth = w; g.setLineDash(dash || []); let s = false; for (let i = i0; i < V.end; i++) if (ok(arr[i])) { s ? g.lineTo(xi(i), y(arr[i])) : g.moveTo(xi(i), y(arr[i])); s = true; } g.stroke(); g.setLineDash([]); };
  line(I.ema200, C.mute, 2, y1, [6, 4]); line(I.ema50, C.ptr, 1.6, y1); line(I.ema20, alpha(C.ink, 0.75), 1.3, y1);
  // mumlar
  for (let i = i0; i < V.end; i++) {
    const up = K.c[i] >= K.o[i], c = up ? C.buy : C.sell, x = xi(i);
    g.strokeStyle = c; g.lineWidth = 1; g.beginPath(); g.moveTo(Math.round(x) + 0.5, y1(K.h[i])); g.lineTo(Math.round(x) + 0.5, y1(K.l[i])); g.stroke();
    const yo = y1(K.o[i]), yc = y1(K.c[i]); g.fillStyle = c; g.fillRect(x - cw * 0.35, Math.min(yo, yc), Math.max(1, cw * 0.7), Math.max(1, Math.abs(yc - yo)));
  }
  // geriye dönük test işlemleri
  for (const t of A.bt.trades) {
    if (t.iIn >= i0 && t.iIn < V.end) { const x = xi(t.iIn), y = t.side > 0 ? y1(K.l[t.iIn]) + 12 : y1(K.h[t.iIn]) - 12; g.fillStyle = t.side > 0 ? C.buy : C.sell; g.beginPath(); if (t.side > 0) { g.moveTo(x, y - 6); g.lineTo(x - 6, y + 5); g.lineTo(x + 6, y + 5); } else { g.moveTo(x, y + 6); g.lineTo(x - 6, y - 5); g.lineTo(x + 6, y - 5); } g.fill(); }
    if (t.iOut >= i0 && t.iOut < V.end) { const x = xi(t.iOut), y = y1(t.exit); g.strokeStyle = t.ret > 0 ? C.buy : C.sell; g.lineWidth = 2; g.beginPath(); g.arc(x, y, 4, 0, 7); g.stroke(); }
  }
  // plan çizgileri
  const P = A.plan;
  if (P && V.end === K.c.length) {
    const lvl = (p, c, t) => { if (p < lo || p > hi) return; const y = Math.round(y1(p)) + 0.5; g.strokeStyle = c; g.setLineDash([4, 4]); g.lineWidth = 1; g.beginPath(); g.moveTo(W - aw - Math.min(160, (W - aw) * 0.35), y); g.lineTo(W - aw, y); g.stroke(); g.setLineDash([]); g.fillStyle = c; g.textAlign = 'right'; g.fillText(t, W - aw - 4, y - 8); g.textAlign = 'left'; };
    lvl(P.stop, C.sell, 'Stop'); P.tps.forEach((t, i) => lvl(t.price, C.buy, 'H' + (i + 1)));
  }
  // son fiyat etiketi
  const lp = S.tick[S.detail.sym]?.c ?? K.c[K.c.length - 1];
  if (lp >= lo && lp <= hi) { const y = y1(lp); g.fillStyle = C.ptr; g.fillRect(W - aw, y - 10, aw, 20); g.fillStyle = '#fff'; g.fillText(px(lp), W - aw + 5, y); }
  // RSI
  const y2 = v => P2[0] + (100 - v) / 100 * (P2[1] - P2[0]);
  g.fillStyle = alpha(C.mute, 0.08); g.fillRect(0, y2(70), W - aw, y2(30) - y2(70));
  g.strokeStyle = C.line; g.setLineDash([3, 3]); for (const v of [30, 70]) { g.beginPath(); g.moveTo(0, y2(v)); g.lineTo(W - aw, y2(v)); g.stroke(); } g.setLineDash([]);
  line(I.rsi, C.ink, 1.3, y2);
  g.fillStyle = C.mute; g.fillText('RSI ' + nf(I.rsi[V.end - 1], 1), W - aw + 6, (P2[0] + P2[1]) / 2);
  // MACD
  let mm = 0; for (let i = i0; i < V.end; i++) mm = Math.max(mm, Math.abs(I.macd.line[i]) || 0, Math.abs(I.macd.signal[i]) || 0, Math.abs(I.macd.hist[i]) || 0);
  const y3 = v => (P3[0] + P3[1]) / 2 - v / (mm || 1) * (P3[1] - P3[0]) / 2 * 0.92;
  for (let i = i0; i < V.end; i++) { const h = I.macd.hist[i]; if (!ok(h)) continue; g.fillStyle = alpha(h >= 0 ? C.buy : C.sell, 0.55); g.fillRect(xi(i) - cw * 0.35, Math.min(y3(0), y3(h)), cw * 0.7, Math.abs(y3(h) - y3(0))); }
  line(I.macd.line, C.ink, 1.2, y3); line(I.macd.signal, C.ptr, 1.2, y3);
  g.fillStyle = C.mute; g.fillText('MACD', W - aw + 6, (P3[0] + P3[1]) / 2);
  g.strokeStyle = C.line; for (const y of [P2[0] - 4, P3[0] - 4]) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }
  // imleç
  const tip = $('#tip'); const hx = S.detail.hover;
  let hi_ = V.end - 1;
  if (hx !== null && hx < W - aw) { hi_ = Math.min(V.end - 1, Math.max(i0, i0 + Math.floor(hx / cw))); g.strokeStyle = alpha(C.ink, 0.35); g.beginPath(); g.moveTo(Math.round(xi(hi_)) + 0.5, 0); g.lineTo(Math.round(xi(hi_)) + 0.5, H); g.stroke(); }
  const sc = A.scores[hi_];
  tip.textContent = `${tdate(K.t[hi_], tf)}  A ${px(K.o[hi_])}  Y ${px(K.h[hi_])}  D ${px(K.l[hi_])}  K ${px(K.c[hi_])}${sc ? '  Puan ' + sc.score : ''}`;
}

function drawEq() {
  const s = $('#eqSvg'); if (!s || !S.detail) return;
  const W = s.clientWidth, H = s.clientHeight; if (!W) return;
  const { A } = S.detail, b = A.bt, cu = b.curve; if (!cu.length) return;
  const c0 = A.k.c[cu[0].i], bh = cu.map(p => A.k.c[p.i] / c0);
  const all = cu.map(p => p.e).concat(bh), mn = Math.min(...all), mx = Math.max(...all);
  const L = 8, R = W < 520 ? 70 : 120, T = 10, B = 10, x = j => L + j / (cu.length - 1) * (W - L - R), y = v => T + (mx - v) / (mx - mn || 1) * (H - T - B);
  const path = arr => arr.map((v, j) => (j ? 'L' : 'M') + x(j).toFixed(1) + ' ' + y(v).toFixed(1)).join('');
  const e1 = cu[cu.length - 1].e, b1 = bh[bh.length - 1];
  let ly1 = y(e1), ly2 = y(b1); if (Math.abs(ly1 - ly2) < 16) { const m = (ly1 + ly2) / 2; ly1 = m + (ly1 <= ly2 ? -9 : 9); ly2 = m + (ly1 <= ly2 ? 9 : -9); }
  s.innerHTML = `<line x1="${L}" x2="${W - R}" y1="${y(1)}" y2="${y(1)}" stroke="var(--line)" stroke-dasharray="3 3"/>
    <path d="${path(bh)}" fill="none" stroke="var(--mute)" stroke-width="1.5"/>
    <path d="${path(cu.map(p => p.e))}" fill="none" stroke="var(--ptr)" stroke-width="2.4"/>
    <text x="${W - R + 6}" y="${ly1}" font-size="13" fill="var(--ink)" dominant-baseline="middle">Sinyal ${pct((e1 - 1) * 100, 0)}</text>
    <text x="${W - R + 6}" y="${ly2}" font-size="13" fill="var(--mute)" dominant-baseline="middle">${W < 520 ? 'Tut' : 'Al-tut'} ${pct((b1 - 1) * 100, 0)}</text>`;
}

/* ---------- piyasa ---------- */
function renderMarket() {
  const f = S.fng, G = S.glob;
  const fr = S.set.watch.map(s => ({ s, f: S.fund[s] })).filter(x => x.f);
  $('#vMarket').innerHTML = `
  <h2 style="font-size:32px;line-height:1.05;margin:4px 0 12px;letter-spacing:-.02em">Piyasa duyarlılığı</h2>
  <div class="grid2">
    <div class="panel"><h2>Korku & Açgözlülük endeksi</h2>
      ${f ? `<div class="fng fig" id="fngBox"><svg id="fngSvg" role="img" aria-label="Endeks ${f.value}"></svg></div>
      <div class="hist" aria-label="Son 30 gün">${f.hist.map(v => `<i title="${v}" style="height:${v}%;background:var(--${v <= 44 ? 'sell' : v <= 55 ? 'hold' : 'buy'});opacity:.7"></i>`).join('')}</div>
      <p class="note">Son 30 gün. ${f.demo ? 'Önizleme değeri.' : 'Kaynak: alternative.me.'} Aşırı korku tarihsel olarak alım fırsatlarına, aşırı açgözlülük düzeltmelere yakın olmuştur; sinyal puanında karşıt gösterge olarak küçük ağırlıkla kullanılır.</p>`
      : '<p class="small">Endeks alınamadı.</p>'}</div>
    <div class="panel"><h2>Toplam piyasa</h2>${G ? `<dl class="kv">
      <dt>Toplam piyasa değeri</dt><dd class="num">${big(G.mcap)}</dd><dt>24 saatlik değişim</dt><dd class="num ${G.chg >= 0 ? 'up' : 'dn'}">${pct(G.chg)}</dd>
      <dt>24 saatlik hacim</dt><dd class="num">${big(G.vol)}</dd><dt>BTC hakimiyeti</dt><dd class="num">%${nf(G.btc, 1)}</dd><dt>ETH hakimiyeti</dt><dd class="num">%${nf(G.eth, 1)}</dd></dl>
      <p class="note">BTC hakimiyeti yükselirken altcoinler genelde BTC'den zayıf kalır. Kaynak: CoinGecko.</p>` : `<p class="small">${S.mode === 'demo' ? 'Önizleme modunda gösterilmez.' : 'Veri alınamadı.'}</p>`}</div>
  </div>
  <div class="panel"><h2>Takip listesi: fonlama ve 24 saat</h2><div class="scroll"><table>
    <thead><tr><th>Coin</th><th class="r">Fiyat</th><th class="r">24s</th><th class="r hide-s">24s aralık</th><th class="r hide-s">Hacim</th><th class="r">Fonlama</th></tr></thead><tbody>
    ${S.set.watch.map(s => { const t = S.tick[s] || {}, fu = S.fund[s]; return `<tr><td><b>${esc(base(s))}</b></td><td class="r num">${px(t.c)}</td><td class="r num ${t.chg >= 0 ? 'up' : 'dn'}">${pct(t.chg)}</td><td class="r num hide-s">${px(t.lo)} – ${px(t.hi)}</td><td class="r num hide-s">${big(t.qv)}</td><td class="r num ${fu ? (fu.rate > 0.0005 ? 'dn' : fu.rate < -0.0003 ? 'up' : '') : ''}">${fu ? nf(fu.rate * 100, 4) + '%' : '–'}</td></tr>`; }).join('')}
    </tbody></table></div>
    <p class="note">Fonlama oranı pozitifse long pozisyonlar short'lara ödeme yapar. %0,05'in üzeri kalabalık long (düşüş riski), negatif değerler kalabalık short (sert yükseliş riski) demektir. ${fr.length ? '' : 'Vadeli verisi bu bölgeden alınamadı.'}</p></div>`;
  const b = $('#fngBox'); if (b) { roMeter.observe(b); drawFng(); }
}
function drawFng() {
  const s = $('#fngSvg'); if (!s || !S.fng) return;
  const W = s.clientWidth, H = s.clientHeight; if (!W) return;
  const v = S.fng.value, cx = W / 2, cy = H - 30, r = Math.min(W / 2 - 20, H - 50);
  const pt = (a, rr) => [cx + rr * Math.cos(Math.PI * (1 - a / 100)), cy - rr * Math.sin(Math.PI * (1 - a / 100))];
  const arc = (a, b, c) => { const [x1, y1] = pt(a, r), [x2, y2] = pt(b, r); return `<path d="M${x1} ${y1} A${r} ${r} 0 0 1 ${x2} ${y2}" stroke="${c}" stroke-width="18" fill="none"/>`; };
  const segs = [[0, 24, 'var(--sell)', 1], [25, 44, 'var(--sell)', .5], [45, 55, 'var(--hold)', .4], [56, 75, 'var(--buy)', .5], [76, 100, 'var(--buy)', 1]];
  const [nx, ny] = pt(v, r - 22);
  s.innerHTML = segs.map(([a, b, c, o]) => `<g opacity="${o}">${arc(a + 0.8, b - 0.8, c)}</g>`).join('') +
    `<line x1="${cx}" y1="${cy}" x2="${nx}" y2="${ny}" stroke="var(--ptr)" stroke-width="4" stroke-linecap="round"/><circle cx="${cx}" cy="${cy}" r="7" fill="var(--ptr)"/>
     <text x="${cx}" y="${cy - r * 0.42}" text-anchor="middle" font-size="40" font-weight="700" fill="var(--ink)" class="num">${v}</text>
     <text x="${cx}" y="${cy + 22}" text-anchor="middle" font-size="15" fill="var(--mute)">${esc(S.fng.cls)}</text>`;
}

/* ---------- ayarlar ---------- */
function renderSettings() {
  const st = S.set, perm = 'Notification' in window ? Notification.permission : 'yok';
  $('#vSettings').innerHTML = `
  <h2 style="font-size:32px;line-height:1.05;margin:4px 0 12px;letter-spacing:-.02em">Ayarlar</h2>
  <div class="grid2">
  <div class="panel"><h2>Takip listesi</h2>
    <form id="addF" class="bar" style="margin:0"><input type="text" id="addSym" placeholder="Örn. PEPE veya ARBUSDT" autocomplete="off" autocapitalize="characters" class="grow" aria-label="Coin sembolü"><button class="btn pri">Ekle</button></form>
    <p class="err" id="addErr"></p>
    <div class="wl">${st.watch.map(s => `<span>${esc(base(s))}<button data-rm="${esc(s)}" aria-label="${esc(base(s))} kaldır">×</button></span>`).join('')}</div>
    <p class="note">Binance spot USDT çiftleri. Liste kısa tutulursa tarama hızlı olur (12–20 coin ideal).</p></div>
  <div class="panel"><h2>Risk yönetimi</h2>
    <div class="field"><label for="balance">Toplam bakiye (USDT)</label><input type="number" id="balance" min="0" step="10" value="${st.balance}" inputmode="decimal"></div>
    <div class="field"><label for="riskPct">İşlem başına risk (% bakiye)</label><input type="number" id="riskPct" min="0.1" max="10" step="0.1" value="${st.riskPct}" inputmode="decimal"><span class="small">Profesyoneller genelde %0,5–2 kullanır. Stop olursa kaybın bu kadar olur.</span></div>
    <div class="field"><label for="feePct">Komisyon (% işlem başı)</label><input type="number" id="feePct" min="0" max="1" step="0.01" value="${st.feePct}" inputmode="decimal"></div>
    <div class="field"><label for="tpR">Testte kâr hedefi (R)</label><input type="number" id="tpR" min="0.5" max="6" step="0.5" value="${st.tpR}" inputmode="decimal"></div>
    <label class="switch"><input type="checkbox" id="shorts" ${st.shorts ? 'checked' : ''}> Testte short işlemleri de say (vadeli)</label></div>
  </div>
  <div class="grid2">
  <div class="panel"><h2>Otomatik yenileme ve bildirim</h2>
    <div class="field"><label for="autoMin">Otomatik tarama</label><select id="autoMin">${[[0, 'Kapalı'], [1, 'Her dakika'], [2, '2 dakikada bir'], [5, '5 dakikada bir'], [15, '15 dakikada bir']].map(([v, t]) => `<option value="${v}" ${+st.autoMin === v ? 'selected' : ''}>${t}</option>`).join('')}</select></div>
    <label class="switch"><input type="checkbox" id="notify" ${st.notify ? 'checked' : ''}> Sinyal değişince bildirim gönder</label>
    <p class="small">Bildirim izni: ${perm === 'granted' ? 'verildi' : perm === 'denied' ? 'reddedildi (tarayıcı ayarlarından aç)' : perm === 'yok' ? 'bu tarayıcı desteklemiyor' : 'henüz istenmedi'}. Bildirimler uygulama açıkken (arka planda sekme olarak da) çalışır; telefon kilitliyken tam kapalı uygulamaya bildirim için ayrı bir sunucu gerekir.</p></div>
  <div class="panel"><h2>Sinyal geçmişi</h2>
    <div class="log">${S.alerts.length ? S.alerts.map(a => `<div><b class="${/al/i.test(a.text) && !/sat/i.test(a.text) ? 'up' : 'dn'}">${esc(base(a.sym))} · ${esc(a.text)}</b> <span class="num">(${a.score > 0 ? '+' : ''}${a.score})</span> · ${TFNAME[a.tf] || ''} · <span class="num">${px(a.price)}</span><br><span class="small">${new Date(a.t).toLocaleString('tr-TR')}</span></div>`).join('') : '<p class="small">Henüz sinyal değişimi kaydedilmedi. Uygulama açık kaldıkça al/sat geçişleri burada birikir.</p>'}</div>
    ${S.alerts.length ? '<button class="btn" id="clrLog" style="margin-top:10px">Geçmişi temizle</button>' : ''}</div>
  </div>
  <div class="panel"><h2>Nasıl çalışır?</h2>
    <p>Her coin için Binance'ten son 500–1000 mum alınır ve yalnız <b>kapanmış</b> mumlarla 10 farklı etken hesaplanır: EMA200 ana trendi, EMA20/50 dizilimi, ADX trend gücü, MACD, RSI, RSI uyumsuzluğu, Stokastik RSI, Bollinger bantları, hacim/OBV ve bir üst zaman diliminin trendi. Bunlara piyasa geneli için Korku & Açgözlülük endeksi ve vadeli fonlama oranı eklenir.</p>
    <p>Her etken −1 (güçlü düşüş) ile +1 (güçlü yükseliş) arasında oy verir. Ağırlıklar piyasa rejimine göre değişir: ADX yüksekse trend göstergeleri, düşükse aşırı alım/satım göstergeleri öne çıkar. Sonuç −100…+100 puandır; ±30 al/sat, ±60 güçlü sinyaldir.</p>
    <p>Stop, son 10 mumun dibi/tepesi ile ATR'ye göre (1–3 ATR arası) belirlenir; hedefler 1,5R, 2,5R ve 4R'dir. Pozisyon büyüklüğü, stop olursa bakiyenin seçtiğin yüzdesinden fazlasını kaybetmeyeceğin şekilde hesaplanır.</p>
    <p><b>Dürüst not:</b> Hiçbir gösterge seti geleceği bilemez. Bu yüzden her coinin detayında aynı kuralların o coin üzerindeki geçmiş sonucunu (geriye dönük test) gösteriyoruz. Kurallar bir coinde geçmişte işe yaramamışsa, o coindeki sinyallere daha az güven.</p>
    <button class="btn" id="resetAll">Tüm ayarları sıfırla</button></div>`;
}
document.addEventListener('submit', async e => {
  if (e.target.id !== 'addF') return; e.preventDefault();
  let s = $('#addSym').value.trim().toUpperCase().replace(/[^A-Z0-9]/g, ''); if (!s) return;
  if (!s.endsWith('USDT')) s += 'USDT';
  const err = $('#addErr'); err.textContent = '';
  if (S.set.watch.includes(s)) { err.textContent = 'Zaten listede.'; return; }
  if (S.mode === 'live') { try { await api(`/api/v3/klines?symbol=${s}&interval=1d&limit=1`); } catch { err.textContent = `${s} Binance'te bulunamadı.`; return; } }
  S.set.watch.push(s); save(); renderSettings(); renderList(); connectWS(); scan();
});
document.addEventListener('click', async e => {
  const rm = e.target.closest('[data-rm]');
  if (rm) { S.set.watch = S.set.watch.filter(x => x !== rm.dataset.rm); delete S.res[rm.dataset.rm]; save(); renderSettings(); renderList(); connectWS(); }
  if (e.target.id === 'clrLog') { S.alerts = []; store.set('alerts', []); renderSettings(); }
  if (e.target.id === 'resetAll') { S.set = Object.assign({}, DEF, { watch: DEF.watch.slice() }); save(); renderSettings(); scan(true); }
});
document.addEventListener('change', async e => {
  const id = e.target.id;
  if (['balance', 'riskPct', 'feePct', 'tpR'].includes(id)) { const v = parseFloat(e.target.value); if (ok(v) && v >= 0) { S.set[id] = v; save(); for (const k in S.res) delete S.res[k]; scan(); } }
  if (id === 'shorts') { S.set.shorts = e.target.checked; save(); scan(); }
  if (id === 'autoMin') { S.set.autoMin = +e.target.value; save(); schedule(); }
  if (id === 'notify') {
    S.set.notify = e.target.checked;
    if (S.set.notify && 'Notification' in window && Notification.permission === 'default') { try { await Notification.requestPermission(); } catch { } }
    save(); renderSettings();
  }
});

/* ---------- zamanlayıcı, PWA ve başlangıç ---------- */
let timer;
function schedule() { clearInterval(timer); if (S.set.autoMin > 0) timer = setInterval(() => { if (document.visibilityState === 'visible' || S.set.notify) scan(); }, S.set.autoMin * 60e3); }
setInterval(status, 15e3);
addEventListener('resize', () => { renderList(); });
if ('serviceWorker' in navigator && location.protocol === 'https:') { navigator.serviceWorker.register('sw.js').catch(() => { }); }

renderList(); route(); status();
scan().then(() => { connectWS(); schedule(); });
}
