{
'use strict';
const E = window.Engine;
const $ = s => document.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const ok = x => typeof x === 'number' && isFinite(x);

/* ---------- ayarlar ve kalıcı durum ---------- */
const DEF = {
  tf: '4h', sort: 'score', balance: 1000, riskPct: 1, feePct: 0.1, tpR: 2, autoMin: 2, notify: false, ver: 2,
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
// sürüm 2: 15dk/1s sinyalleri testte zarar ettirdiği için varsayılan periyot 4 saat
if ((store.get('settings', {}).ver || 1) < 2) { if (S.set.tf === '15m' || S.set.tf === '1h') S.set.tf = '4h'; delete S.set.shorts; S.set.ver = 2; store.set('settings', S.set); }
S.dtf = S.set.tf;
const save = () => store.set('settings', S.set);

const TFS = [['15m', '15dk'], ['1h', '1s'], ['4h', '4s'], ['1d', '1g']];
const HTF = { '15m': '1h', '1h': '4h', '4h': '1d', '1d': '1w' };
const TFNAME = { '15m': '15 dk', '1h': '1 saat', '4h': '4 saat', '1d': '1 gün', '1w': '1 hafta' };
const LIM = 1000, HLIM = 500; // liste, detay ve periyot tablosu aynı veriyle aynı puanı üretir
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
    // Binance vadeli API'si tarayıcıya izin vermiyor (CORS); fonlama oranı Gate.io'dan, 8 saatliğe çevrilerek alınır
    getJSON('https://api.gateio.ws/api/v4/futures/usdt/contracts', 20000).then(j => {
      S.fund = {};
      for (const x of j) { const r = +x.funding_rate, iv = +x.funding_interval || 28800; if (ok(r)) S.fund[x.name.replace('_', '')] = { rate: r * 28800 / iv, mark: +x.mark_price, next: x.funding_next_apply * 1000 }; }
    })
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
  let htf = null, htfK = null;
  if (hrows) { htfK = E.fromBinance(hrows); htf = E.htfTrend(E.indicators(htfK)); }
  const ctx = { htf, htfName: TFNAME[HTF[tf]], fng: S.fng ? S.fng.value : null, funding: extra.funding };
  const A = E.analyze(k, { ctx, htfK, tf, balance: S.set.balance, riskPct: S.set.riskPct, feePct: S.set.feePct, tpR: S.set.tpR });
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
    renderList(); if (S.view === 'panel') renderPanel();
  });
  S.lastScan = Date.now(); S.scanning = false; $('#refresh').classList.remove('spin');
  $('#scanNote').textContent = (errs.length ? `Alınamayan: ${errs.join(', ')}. ` : '') + `Sinyaller ${TFNAME[tf]} grafikte kapanmış mumlara göre hesaplanır; açık mum sinyali değiştirmez.`;
  status(); renderList();
  if (S.view === 'market') renderMarket();
  if (S.view === 'panel') renderPanel();
  oppScan();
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
  opp: '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="4"/><circle cx="12" cy="12" r=".8" fill="currentColor"/>',
  news: '<rect x="4" y="5" width="16" height="14" rx="2"/><path d="M8 9h8M8 12h8M8 15h5"/>',
  market: '<circle cx="12" cy="13" r="8"/><path d="M12 13l4-4"/><path d="M12 3v2"/>',
  panel: '<rect x="3" y="4" width="7" height="7" rx="1.5"/><rect x="14" y="4" width="7" height="5" rx="1.5"/><rect x="14" y="13" width="7" height="7" rx="1.5"/><rect x="3" y="15" width="7" height="5" rx="1.5"/>',
  settings: '<circle cx="12" cy="12" r="3"/><path d="M19 12a7 7 0 0 0-.1-1.2l2-1.6-2-3.4-2.4 1a7 7 0 0 0-2-1.2L14 3h-4l-.5 2.6a7 7 0 0 0-2 1.2l-2.4-1-2 3.4 2 1.6a7 7 0 0 0 0 2.4l-2 1.6 2 3.4 2.4-1a7 7 0 0 0 2 1.2L10 21h4l.5-2.6a7 7 0 0 0 2-1.2l2.4 1 2-3.4-2-1.6c.1-.4.1-.8.1-1.2z"/>'
};
const TABS = [['sinyaller', 'list', 'Sinyaller'], ['panel', 'panel', 'Panel'], ['firsatlar', 'opp', 'Fırsatlar'], ['coin', 'coin', 'Grafik'], ['haberler', 'news', 'Haberler'], ['piyasa', 'market', 'Piyasa'], ['ayarlar', 'settings', 'Ayarlar']];
function tabsHtml(bottom) {
  return TABS.filter(t => !(bottom && t[0] === 'ayarlar')).map(([h, ic, t]) => `<button class="tab" data-go="${h}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[ic]}</svg>${t}</button>`).join('');
}
$('#tabsTop').innerHTML = tabsHtml(false); $('#tabsBottom').innerHTML = tabsHtml(true);
const wide = () => matchMedia('(min-width:900px)').matches;

function route() {
  const h = (location.hash || '#sinyaller').slice(1);
  let view = 'list';
  if (h.startsWith('coin-')) { view = 'coin'; const s = h.slice(5).toUpperCase(); if (s !== S.sel) { S.sel = s; loadDetail(s); } }
  else if (h === 'coin') { view = 'coin'; if (!S.sel) S.sel = S.set.watch[0]; loadDetail(S.sel); }
  else if (h === 'piyasa') view = 'market';
  else if (h === 'panel') view = 'panel';
  else if (h === 'firsatlar') view = 'opp';
  else if (h === 'haberler') view = 'news';
  else if (h === 'ayarlar') view = 'settings';
  S.view = view;
  $('#split').style.display = view === 'list' || view === 'coin' ? '' : 'none';
  $('#vList').classList.toggle('on', view === 'list');
  $('#vDetail').classList.toggle('on', view === 'coin');
  $('#vMarket').classList.toggle('on', view === 'market');
  $('#vSettings').classList.toggle('on', view === 'settings');
  $('#vOpp').classList.toggle('on', view === 'opp');
  $('#vNews').classList.toggle('on', view === 'news');
  $('#vPanel').classList.toggle('on', view === 'panel');
  const cur = { list: 'sinyaller', coin: wide() ? 'sinyaller' : 'coin', market: 'piyasa', settings: 'ayarlar', opp: 'firsatlar', news: 'haberler', panel: 'panel' }[view];
  for (const b of document.querySelectorAll('.tab')) b.toggleAttribute('aria-current', b.dataset.go === cur), b.dataset.go === cur && b.setAttribute('aria-current', 'page');
  if (view === 'market') renderMarket();
  if (view === 'panel') renderPanel();
  if (view === 'settings') renderSettings();
  if (view === 'opp') { renderOpp(); oppScan(); }
  if (view === 'news') { renderNews(); loadNews(); }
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
  t.innerHTML = S.mode === 'live' ? (S.lastScan ? 'Canlı<span class="ago"> · ' + ago(S.lastScan) + '</span>' : 'Canlı') : S.mode === 'demo' ? 'Önizleme' : 'Bağlanıyor…';
  $('#banner').innerHTML = S.mode === 'demo' ? `<div class="banner"><b>Önizleme modu.</b> Bu ortam borsaya bağlanamıyor; fiyatlar ve sinyaller <b>rastgele üretilmiş örnek veridir</b>, gerçek piyasayı göstermez. Uygulamayı kendi tarayıcında açtığında canlı Binance verisi kullanılır. <button class="btn" data-retry style="min-height:36px;margin-left:6px">Tekrar dene</button></div>` : '';
}
document.addEventListener('click', e => { if (e.target.closest('[data-retry]')) { S.mode = 'connecting'; scan(true).then(connectWS); } });

/* liste */
function tfChips(cur, attr) { return TFS.map(([v, t]) => `<button class="chip" ${attr}="${v}" aria-pressed="${v === cur}">${t}</button>`).join(''); }
function miniScale(score) {
  const p = (score + 100) / 2;
  return `<div class="mini" aria-hidden="true"><div class="trk"></div>${[20, 35, 65, 80].map(x => `<i class="tick" style="left:${x}%"></i>`).join('')}<i class="ptr" style="left:${p}%"></i></div>`;
}
function spark(arr, side) {
  const mn = Math.min(...arr), mx = Math.max(...arr), W = 84, H = 30;
  const pts = arr.map((v, i) => `${(i / (arr.length - 1) * W).toFixed(1)},${(2 + (mx - v) / (mx - mn || 1) * (H - 4)).toFixed(1)}`).join(' ');
  const c = arr[arr.length - 1] >= arr[0] ? 'var(--buy)' : 'var(--sell)';
  return `<svg class="spark" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" aria-hidden="true"><polyline points="${pts}" fill="none" stroke="${c}" stroke-width="1.6" vector-effect="non-scaling-stroke" stroke-linejoin="round"/></svg>`;
}
function renderList() {
  $('#tfChips').innerHTML = tfChips(S.set.tf, 'data-tf');
  $('#sort').value = S.set.sort;
  const items = S.set.watch.map(s => ({ s, r: S.res[s] && S.res[s].tf === S.set.tf ? S.res[s] : null }));
  const sc = x => x.r?.A?.last ? x.r.A.last.score : -999;
  const ch = x => S.tick[x.s]?.chg ?? x.r?.chg ?? -999;
  const so = S.set.sort;
  items.sort((a, b) => so === 'score' ? sc(b) - sc(a) : so === '-score' ? (sc(a) === -999 ? 1 : sc(b) === -999 ? -1 : sc(a) - sc(b)) : so === 'chg' ? ch(b) - ch(a) : a.s.localeCompare(b.s));
  const done = S.set.watch.map(x => S.res[x]).filter(r => r && r.A && r.tf === S.set.tf);
  const nb = done.filter(r => r.A.label.side > 0).length, ns = done.filter(r => r.A.label.side < 0).length;
  const btc = S.tick.BTCUSDT;
  $('#strip').innerHTML = `<div><span>Al sinyali</span><b class="up num">${nb}</b></div><div><span>Sat sinyali</span><b class="dn num">${ns}</b></div>
    <div><span>Korku/Açgözlülük</span><b class="num">${S.fng ? S.fng.value : '–'}</b></div><div><span>BTC</span><b class="num ${btc && btc.chg >= 0 ? 'up' : btc ? 'dn' : ''}">${btc ? pct(btc.chg, 1) : '–'}</b></div>`;
  if (!S.set.watch.length) { $('#list').innerHTML = '<div class="panel empty">Takip listen boş. Ayarlar sekmesinden coin ekle.</div>'; return; }
  $('#list').innerHTML = items.map(({ s, r }) => {
    if (!r) return `<div class="skel" aria-label="${esc(base(s))} yükleniyor"></div>`;
    if (r.err) return `<div class="row"><span class="sym">${esc(base(s))}</span><span></span><span class="err" style="grid-column:span 2">Veri alınamadı (${esc(r.err)})</span></div>`;
    const A = r.A, L = A.label, t = S.tick[s], price = t?.c ?? r.close, chg = t?.chg ?? r.chg;
    return `<button class="row${S.sel === s && wide() ? ' sel' : ''}" data-coin="${esc(s)}">
      <span><span class="sym">${esc(base(s))}</span> <span class="small">/USDT</span><br><span class="px num" data-live="${esc(s)}" data-k="px">${px(price)}</span></span>
      <span class="sparkw" data-fsopen="${esc(s)}|${S.set.tf}" title="Grafiği tam ekran aç">${spark(A.k.c.slice(-48), L.side)}</span>
      <span class="num chg ${chg >= 0 ? 'up' : 'dn'}" data-live="${esc(s)}" data-k="chg">${pct(chg)}</span>
      <span class="pill p-${L.key}" ${L.blocked ? `title="${esc(L.blocked.text)} sinyali filtreye takıldı: ${esc(L.blocked.reasons[0])}"` : ''}>${L.blocked ? 'Bekle · filtre' : L.text} <span class="num">${A.last.score > 0 ? '+' : ''}${A.last.score}</span></span>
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
  D.view.n0 = D.view.n0 || D.view.n;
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
    <div class="panel"><h2>${P ? (P.side > 0 ? 'Alım planı (long)' : 'Satış planı (short / çıkış)') : 'İşlem planı'}</h2>${planHtml(P, price, L)}</div>
    <div class="panel"><h2>Zaman dilimleri</h2><div id="mtf">${S.mtf.sym === sym ? mtfHtml() : '<p class="small">Hesaplanıyor…</p>'}</div>
      ${ok(fr) ? `<p class="note">Vadeli fonlama oranı: <b class="num">${nf(fr * 100, 4)}%</b> (8 saatlik)</p>` : ''}</div>
  </div>
  <div class="panel">
    <div class="bar" style="margin-bottom:6px"><h2 style="margin:0">Grafik</h2><span class="grow"></span>
      <button class="ib" data-zoom="-1" aria-label="Uzaklaş">−</button><button class="ib" data-zoom="1" aria-label="Yakınlaş">+</button><button class="ib" data-zoom="0" aria-label="Sıfırla" title="Son mumlara dön">⟲</button>
      <button class="btn pri" data-fsopen="${esc(sym)}|${tf}"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" style="vertical-align:-3px;margin-right:6px"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>Tam ekran</button></div>
    <div class="tip" id="tip"></div>
    <div class="chart" id="chart"><canvas id="cv"></canvas></div>
    <div class="legend"><span><i class="sw sw-ema20"></i>EMA20</span><span><i class="sw sw-ema50"></i>EMA50</span><span><i class="sw sw-ema200"></i>EMA200</span><span><i class="sw sw-bb"></i>Bollinger</span><span>▲▼ test işlemleri</span><span>Grafiğe dokun: tam ekran, tüm göstergeler</span></div>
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
function planHtml(P, price, L) {
  if (!P && L && L.blocked) return `<p><b style="color:var(--warn)">Puan "${esc(L.blocked.text)}" diyor ama işlem açılmaz.</b> Sinyal şu filtreye takıldı:</p>
    <ul>${L.blocked.reasons.map(r => `<li>${esc(r)}</li>`).join('')}</ul>
    <p class="note">Geçmiş testte zararın çoğu bu tür işlemlerden geldi: trende karşı açılan pozisyonlar, dar stoplar ve kısa periyotlarda komisyonun riski yemesi.</p>`;
  if (!P) return `<p>Net bir sinyal yok. Beklemek de bir pozisyondur: puan ±30'u geçince ve filtreler uygun olunca burada giriş, stop ve hedefler oluşur.</p>`;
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
    <dt>Stop olursa kayıp</dt><dd class="num dn">−${nf(P.riskAmt, 2)} USDT <span class="small">(komisyon dahil)</span></dd>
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
    ${from} tarihinden beri; long ve short, uygulamada gösterilen sinyallerle aynı filtreler (trend yönü, üst periyot, maliyet), sinyalden sonraki mumun açılışında giriş, ATR tabanlı stop, ${nf(S.set.tpR, 1)}R hedef, işlem başı %${nf(S.set.feePct, 2)} komisyon ve %0,05 kayma dahil. Duyarlılık etkenleri (korku endeksi, fonlama) geçmiş için bilinmediğinden testte yok. ${E.FILTER.tf[A.tf] === 'off' ? '<b style="color:var(--warn)">Bu periyotta işlem planı verilmiyor; test yalnız bilgi amaçlı.</b> ' : ''}${b.count < 15 ? 'İşlem sayısı az; sonuç istatistiksel olarak zayıf.' : ''}</p>
    <details><summary>Son işlemler</summary><div class="scroll"><table><thead><tr><th>Yön</th><th>Giriş</th><th class="r">Fiyat</th><th class="r">Sonuç</th><th class="hide-s">Çıkış nedeni</th></tr></thead><tbody>
    ${b.trades.slice(-12).reverse().map(t => `<tr><td>${t.side > 0 ? 'Long' : 'Short'}</td><td class="num">${tdate(A.k.t[t.iIn], A.tf)}</td><td class="r num">${px(t.entry)}</td><td class="r num ${t.ret > 0 ? 'up' : 'dn'}">${pct(t.ret * 100, 1)}</td><td class="hide-s">${t.why}</td></tr>`).join('')}</tbody></table></div></details>`;
}

/* ---------- çizimler ---------- */
function drawAll() { drawMeter(); drawChart(); drawFs(); drawEq(); drawFng(); drawHero(); for (const s of document.querySelectorAll('svg[data-ladder]')) drawLadder(s); }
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

/* ---------- grafik motoru (detay ve tam ekran aynı kodu kullanır) ---------- */
const IND = [['ema20', 'EMA 20'], ['ema50', 'EMA 50'], ['ema200', 'EMA 200'], ['bb', 'Bollinger'], ['vol', 'Hacim'], ['plan', 'Giriş / SL / TP'], ['trades', 'Test işlemleri'],
  ['rsi', 'RSI'], ['macd', 'MACD'], ['srsi', 'Stoch RSI'], ['adx', 'ADX / DI'], ['obv', 'OBV']];
const SUBS = ['rsi', 'macd', 'srsi', 'adx', 'obv'];
const SMALL_IND = { ema20: 1, ema50: 1, ema200: 1, bb: 1, vol: 1, plan: 1, trades: 1, rsi: 1, macd: 1 };
S.fsInd = Object.assign({ ema20: 1, ema50: 1, ema200: 1, bb: 1, vol: 1, plan: 1, trades: 1, rsi: 1, macd: 1, srsi: 1, adx: 1, obv: 0 }, store.get('fsInd', {}));
S.fs = null;
const axisW = W => W < 520 ? 58 : 72;
function setN(D, n) {
  const V = D.view, len = D.A.k.c.length;
  V.n = Math.round(Math.min(len, Math.max(20, n))); V.end = Math.max(V.n, Math.min(len, V.end));
}
function zoomD(D, d) { if (!D) return; if (d === 0) { D.view.end = D.A.k.c.length; setN(D, D.view.n0); } else setN(D, D.view.n * (d > 0 ? 0.8 : 1.25)); }
function bindChart(cv, getD, redraw, onTap) {
  const pts = new Map(); let drag = null, pinch = null;
  cv.onpointerdown = e => {
    const D = getD(); if (!D) return;
    pts.set(e.pointerId, e.clientX); try { cv.setPointerCapture(e.pointerId); } catch { }
    if (pts.size === 1) drag = { x: e.clientX, end: D.view.end, moved: false };
    else if (pts.size === 2) { const [a, b] = [...pts.values()]; pinch = { d: Math.abs(a - b) || 1, n: D.view.n }; drag = null; }
  };
  cv.onpointermove = e => {
    const D = getD(); if (!D) return;
    const r = cv.getBoundingClientRect(), V = D.view;
    if (pts.has(e.pointerId)) pts.set(e.pointerId, e.clientX);
    if (pinch && pts.size === 2) { const [a, b] = [...pts.values()]; setN(D, pinch.n * pinch.d / (Math.abs(a - b) || 1)); }
    else if (drag && pts.size === 1) {
      const dx = e.clientX - drag.x; if (Math.abs(dx) > 8) drag.moved = true;
      if (drag.moved) { const cw = (r.width - axisW(r.width)) / V.n; V.end = Math.round(Math.min(D.A.k.c.length, Math.max(V.n, drag.end - dx / cw))); }
    }
    D.hover = e.clientX - r.left; redraw();
  };
  cv.onpointerup = cv.onpointercancel = e => {
    const tap = drag && !drag.moved && pts.size === 1 && e.type === 'pointerup';
    pts.delete(e.pointerId); if (pts.size < 2) pinch = null; drag = null;
    if (tap && onTap) onTap();
  };
  cv.onpointerleave = e => { if (e.pointerType === 'mouse') { const D = getD(); if (D) { D.hover = null; redraw(); } } };
  cv.onwheel = e => { const D = getD(); if (!D) return; e.preventDefault(); zoomD(D, e.deltaY < 0 ? 1 : -1); redraw(); };
}
function setupChart() {
  const box = $('#chart'), cv = $('#cv'); if (!box) return;
  roMeter.disconnect(); roMeter.observe(box); const m = $('#meter'); if (m) roMeter.observe(m); const q = $('#eq'); if (q) roMeter.observe(q);
  const fc = $('#fsChart'); if (S.fs && fc) roMeter.observe(fc);
  bindChart(cv, () => S.detail, drawChart, () => openFs(S.detail.sym, S.detail.tf));
}
function drawChart() { const cv = $('#cv'); if (cv && S.detail) drawChartTo(cv, $('#tip'), S.detail, SMALL_IND); }
function drawFs() { const cv = $('#fcv'); if (cv && S.fs && S.fs.A) drawChartTo(cv, $('#ftip'), S.fs, S.fsInd); }
document.addEventListener('click', e => {
  const z = e.target.closest('[data-zoom]'); if (!z) return;
  if (z.closest('#fs')) { zoomD(S.fs, +z.dataset.zoom); drawFs(); } else { zoomD(S.detail, +z.dataset.zoom); drawChart(); }
});

function drawChartTo(cv, tip, D, ind) {
  const W = cv.clientWidth, H = cv.clientHeight; if (!W || !H) return;
  const dpr = devicePixelRatio || 1; cv.width = W * dpr; cv.height = H * dpr;
  const g = cv.getContext('2d'); g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H);
  const { A, view: V, tf } = D, I = A.I, K = A.k, aw = axisW(W), i0 = V.end - V.n;
  const Pl = A.plan, atEnd = !!ind.plan && !!Pl && V.end === K.c.length, padN = atEnd ? Math.max(6, Math.round(V.n * 0.22)) : 0;
  const cw = (W - aw) / (V.n + padN);
  const C = { buy: col('buy'), sell: col('sell'), ink: col('ink'), mute: col('mute'), line: col('line'), ptr: col('ptr'), blue: col('blue'), violet: col('violet') };
  const subs = SUBS.filter(k => ind[k]);
  let subH = subs.length ? Math.max(56, Math.min(120, H * 0.16)) : 0;
  if (H - subs.length * subH < H * 0.42) subH = H * 0.58 / subs.length;
  const mainB = H - subs.length * subH;
  const P1 = [0, mainB - (subs.length ? 6 : 0)];
  const xi = i => (i - i0 + 0.5) * cw;
  g.font = '12px Geist, system-ui, sans-serif'; g.textBaseline = 'middle'; g.textAlign = 'left';
  const line = (arr, c, w, y, dash) => { g.beginPath(); g.strokeStyle = c; g.lineWidth = w; g.setLineDash(dash || []); let st = false; for (let i = i0; i < V.end; i++) if (ok(arr[i])) { st ? g.lineTo(xi(i), y(arr[i])) : g.moveTo(xi(i), y(arr[i])); st = true; } g.stroke(); g.setLineDash([]); };
  const hline = (y, c, dash) => { g.strokeStyle = c; g.lineWidth = 1; g.setLineDash(dash || []); g.beginPath(); g.moveTo(0, Math.round(y) + 0.5); g.lineTo(W - aw, Math.round(y) + 0.5); g.stroke(); g.setLineDash([]); };
  // ana panel ölçeği
  let lo = Infinity, hi = -Infinity;
  for (let i = i0; i < V.end; i++) {
    lo = Math.min(lo, K.l[i]); hi = Math.max(hi, K.h[i]);
    if (ind.bb && ok(I.bb.lo[i])) { lo = Math.min(lo, I.bb.lo[i]); hi = Math.max(hi, I.bb.up[i]); }
  }
  if (atEnd) { lo = Math.min(lo, Pl.stop, Pl.tps[1].price); hi = Math.max(hi, Pl.stop, Pl.tps[1].price); }
  const pad = (hi - lo) * 0.06; lo -= pad; hi += pad;
  const y1 = p => P1[0] + 8 + (hi - p) / (hi - lo) * (P1[1] - P1[0] - 16);
  const stepRaw = (hi - lo) / Math.max(3, Math.round((P1[1] - P1[0]) / 70)), mag = 10 ** Math.floor(Math.log10(stepRaw)), step = [1, 2, 2.5, 5, 10].map(m => m * mag).find(x => x >= stepRaw);
  g.fillStyle = C.mute;
  for (let p = Math.ceil(lo / step) * step; p < hi; p += step) { hline(y1(p), alpha(C.line, 0.7)); g.fillStyle = C.mute; g.fillText(px(p), W - aw + 6, y1(p)); }
  // zaman ekseni (dikey ızgara)
  const every = Math.max(1, Math.round(V.n / Math.max(2, Math.floor((W - aw) / 110))));
  g.textAlign = 'center';
  for (let i = i0; i < V.end; i++) if ((i - i0) % every === Math.floor(every / 2)) { g.strokeStyle = alpha(C.line, 0.45); g.beginPath(); g.moveTo(Math.round(xi(i)) + 0.5, 0); g.lineTo(Math.round(xi(i)) + 0.5, H); g.stroke(); }
  g.textAlign = 'left';
  if (ind.vol) {
    let vmax = 0; for (let i = i0; i < V.end; i++) vmax = Math.max(vmax, K.v[i]);
    for (let i = i0; i < V.end; i++) { const h = K.v[i] / vmax * (P1[1] - P1[0]) * 0.18; g.fillStyle = alpha(K.c[i] >= K.o[i] ? C.buy : C.sell, 0.22); g.fillRect(xi(i) - cw * 0.35, P1[1] - h, cw * 0.7, h); }
  }
  if (ind.bb) {
    g.beginPath(); let st = false;
    for (let i = i0; i < V.end; i++) if (ok(I.bb.up[i])) { st ? g.lineTo(xi(i), y1(I.bb.up[i])) : g.moveTo(xi(i), y1(I.bb.up[i])); st = true; }
    for (let i = V.end - 1; i >= i0; i--) if (ok(I.bb.lo[i])) g.lineTo(xi(i), y1(I.bb.lo[i]));
    g.fillStyle = alpha(C.blue, 0.07); g.fill();
    line(I.bb.up, alpha(C.blue, 0.45), 1, y1); line(I.bb.lo, alpha(C.blue, 0.45), 1, y1); line(I.bb.mid, alpha(C.blue, 0.35), 1, y1, [2, 3]);
  }
  if (ind.ema200) line(I.ema200, C.violet, 2, y1, [6, 4]);
  if (ind.ema50) line(I.ema50, C.ptr, 1.6, y1);
  if (ind.ema20) line(I.ema20, alpha(C.ink, 0.8), 1.3, y1);
  for (let i = i0; i < V.end; i++) {
    const up = K.c[i] >= K.o[i], c = up ? C.buy : C.sell, x = xi(i);
    g.strokeStyle = c; g.lineWidth = 1; g.beginPath(); g.moveTo(Math.round(x) + 0.5, y1(K.h[i])); g.lineTo(Math.round(x) + 0.5, y1(K.l[i])); g.stroke();
    const yo = y1(K.o[i]), yc = y1(K.c[i]); g.fillStyle = c; g.fillRect(x - cw * 0.36, Math.min(yo, yc), Math.max(1, cw * 0.72), Math.max(1, Math.abs(yc - yo)));
  }
  if (ind.trades) for (const t of A.bt.trades) {
    if (t.iIn >= i0 && t.iIn < V.end) { const x = xi(t.iIn), y = t.side > 0 ? y1(K.l[t.iIn]) + 12 : y1(K.h[t.iIn]) - 12; g.fillStyle = t.side > 0 ? C.buy : C.sell; g.beginPath(); if (t.side > 0) { g.moveTo(x, y - 6); g.lineTo(x - 6, y + 5); g.lineTo(x + 6, y + 5); } else { g.moveTo(x, y + 6); g.lineTo(x - 6, y - 5); g.lineTo(x + 6, y - 5); } g.fill(); }
    if (t.iOut >= i0 && t.iOut < V.end) { const x = xi(t.iOut), y = y1(t.exit); g.strokeStyle = t.ret > 0 ? C.buy : C.sell; g.lineWidth = 2; g.beginPath(); g.arc(x, y, 4, 0, 7); g.stroke(); }
  }
  if (atEnd) {
    const x0 = xi(K.c.length - 1) + cw, x1 = W - aw - 2, yc = v => Math.max(P1[0], Math.min(P1[1], y1(v)));
    const yE = yc(Pl.entry), yS = yc(Pl.stop), yT = yc(Pl.tps[2].price);
    g.fillStyle = alpha(C.sell, 0.18); g.fillRect(x0, Math.min(yE, yS), x1 - x0, Math.abs(yS - yE));
    g.fillStyle = alpha(C.buy, 0.15); g.fillRect(x0, Math.min(yE, yT), x1 - x0, Math.abs(yT - yE));
    const lvl = (p, c, t, w) => { if (p < lo || p > hi) return; const y = Math.round(y1(p)) + 0.5; g.strokeStyle = c; g.lineWidth = w; g.beginPath(); g.moveTo(x0, y); g.lineTo(x1, y); g.stroke(); g.fillStyle = c; g.font = '600 11px Geist, system-ui, sans-serif'; g.fillText(t, x0 + 4, y + (p === Pl.entry ? -8 : (y > yE ? 8 : -8))); g.font = '12px Geist, system-ui, sans-serif'; };
    lvl(Pl.stop, C.sell, 'SL ' + px(Pl.stop), 1.5); Pl.tps.forEach((t, i) => lvl(t.price, C.buy, 'TP' + (i + 1) + ' ' + px(t.price), 1)); lvl(Pl.entry, C.ink, 'Giriş', 1.5);
  }
  const lp = S.tick[D.sym]?.c ?? K.c[K.c.length - 1];
  if (lp >= lo && lp <= hi) { const y = y1(lp); hline(y, alpha(C.ptr, 0.5), [2, 3]); g.fillStyle = C.ptr; g.fillRect(W - aw, y - 10, aw, 20); g.fillStyle = '#fff'; g.fillText(px(lp), W - aw + 5, y); }
  // alt paneller
  subs.forEach((k, j) => {
    const T = mainB + j * subH + 6, B = mainB + (j + 1) * subH - 4, mid = (T + B) / 2;
    g.strokeStyle = C.line; g.beginPath(); g.moveTo(0, T - 5.5); g.lineTo(W, T - 5.5); g.stroke();
    const lab = (t, c) => { g.fillStyle = c || C.mute; g.fillText(t, W - aw + 6, mid); };
    const scale = (arrs, fixed) => {
      let mn = fixed ? fixed[0] : Infinity, mx = fixed ? fixed[1] : -Infinity;
      if (!fixed) for (const a of arrs) for (let i = i0; i < V.end; i++) if (ok(a[i])) { mn = Math.min(mn, a[i]); mx = Math.max(mx, a[i]); }
      return v => T + (mx - v) / (mx - mn || 1) * (B - T);
    };
    const last = arr => arr[V.end - 1];
    if (k === 'rsi') {
      const y = scale(null, [0, 100]); g.fillStyle = alpha(C.violet, 0.08); g.fillRect(0, y(70), W - aw, y(30) - y(70));
      hline(y(70), C.line, [3, 3]); hline(y(30), C.line, [3, 3]); line(I.rsi, C.violet, 1.4, y); lab('RSI ' + nf(last(I.rsi), 1));
    } else if (k === 'macd') {
      let mm = 0; for (let i = i0; i < V.end; i++) mm = Math.max(mm, Math.abs(I.macd.line[i]) || 0, Math.abs(I.macd.signal[i]) || 0, Math.abs(I.macd.hist[i]) || 0);
      const y = v => mid - v / (mm || 1) * (B - T) / 2 * 0.95;
      for (let i = i0; i < V.end; i++) { const h = I.macd.hist[i]; if (!ok(h)) continue; g.fillStyle = alpha(h >= 0 ? C.buy : C.sell, 0.6); g.fillRect(xi(i) - cw * 0.35, Math.min(y(0), y(h)), cw * 0.7, Math.abs(y(h) - y(0))); }
      line(I.macd.line, C.blue, 1.3, y); line(I.macd.signal, C.ptr, 1.3, y); lab('MACD');
    } else if (k === 'srsi') {
      const y = scale(null, [0, 100]); hline(y(80), C.line, [3, 3]); hline(y(20), C.line, [3, 3]);
      line(I.srsi.k, C.blue, 1.3, y); line(I.srsi.d, C.ptr, 1.3, y); lab('Stoch ' + nf(last(I.srsi.k), 0));
    } else if (k === 'adx') {
      const y = scale([I.adx.adx, I.adx.pdi, I.adx.mdi]); hline(y(25), C.line, [3, 3]);
      line(I.adx.pdi, alpha(C.buy, 0.9), 1.2, y); line(I.adx.mdi, alpha(C.sell, 0.9), 1.2, y); line(I.adx.adx, C.ink, 1.8, y); lab('ADX ' + nf(last(I.adx.adx), 0));
    } else if (k === 'obv') {
      const y = scale([I.obv, I.obvEma]); line(I.obv, C.blue, 1.3, y); line(I.obvEma, C.ptr, 1.2, y); lab('OBV');
    }
  });
  // imleç ve bilgi satırı
  const hx = D.hover; let h = V.end - 1;
  if (hx !== null && hx !== undefined && hx < W - aw) {
    h = Math.min(V.end - 1, Math.max(i0, i0 + Math.floor(hx / cw)));
    g.strokeStyle = alpha(C.ink, 0.4); g.setLineDash([3, 3]); g.beginPath(); g.moveTo(Math.round(xi(h)) + 0.5, 0); g.lineTo(Math.round(xi(h)) + 0.5, H); g.stroke(); g.setLineDash([]);
    g.fillStyle = C.ink; g.textAlign = 'center'; const tl = tdate(K.t[h], tf); const tw = g.measureText(tl).width + 12;
    g.fillStyle = alpha(C.line, 1); g.fillRect(Math.min(W - aw - tw, Math.max(0, xi(h) - tw / 2)), H - 18, tw, 18); g.fillStyle = C.ink; g.fillText(tl, Math.min(W - aw - tw / 2, Math.max(tw / 2, xi(h))), H - 9); g.textAlign = 'left';
  }
  const sc = A.scores[h], chg = (K.c[h] / K.o[h] - 1) * 100;
  if (tip) tip.innerHTML = `<b>${esc(tdate(K.t[h], tf))}</b> A <span class="num">${px(K.o[h])}</span> Y <span class="num">${px(K.h[h])}</span> D <span class="num">${px(K.l[h])}</span> K <span class="num ${chg >= 0 ? 'up' : 'dn'}">${px(K.c[h])} (${pct(chg)})</span>${sc ? ` · Puan <b class="${sc.score >= 30 ? 'up' : sc.score <= -30 ? 'dn' : ''}">${sc.score > 0 ? '+' : ''}${sc.score}</b>` : ''}${ok(I.rsi[h]) ? ` · RSI ${nf(I.rsi[h], 0)}` : ''}`;
}

/* ---------- tam ekran grafik ---------- */
const fsEl = document.createElement('div');
fsEl.id = 'fs'; fsEl.className = 'fs'; fsEl.hidden = true; fsEl.setAttribute('role', 'dialog'); fsEl.setAttribute('aria-modal', 'true'); fsEl.setAttribute('aria-label', 'Tam ekran grafik');
document.body.appendChild(fsEl);
async function openFs(sym, tf) {
  S.fs = { sym, tf, A: null, view: null, hover: null };
  fsEl.hidden = false; document.documentElement.classList.add('modal');
  renderFs();
  try {
    const [rows, hrows] = await Promise.all([klines(sym, tf, LIM), klines(sym, HTF[tf], HLIM)]);
    if (!S.fs || S.fs.sym !== sym || S.fs.tf !== tf) return;
    const A = analyzeRows(rows, hrows, tf, { funding: S.fund[sym]?.rate });
    const n0 = Math.min(wide() ? 180 : 90, A.k.c.length);
    Object.assign(S.fs, { A, view: { n: n0, n0, end: A.k.c.length } });
    renderFs();
  } catch (e) { const b = $('#fsChart'); if (b) b.innerHTML = `<p class="err" style="padding:16px">Grafik yüklenemedi: ${esc(e.message)}</p>`; }
}
function closeFs() { S.fs = null; fsEl.hidden = true; fsEl.innerHTML = ''; document.documentElement.classList.remove('modal'); }
function renderFs() {
  const F = S.fs; if (!F) return;
  const A = F.A, t = S.tick[F.sym], L = A?.label;
  fsEl.innerHTML = `
  <div class="fsbar">
    <div class="fst"><b>${esc(base(F.sym))}</b><span class="sub">/USDT</span><span class="num" data-live="${esc(F.sym)}" data-k="px">${px(t?.c ?? A?.k.c.at(-1))}</span>
      ${L ? `<span class="pill p-${L.key}">${L.text} <span class="num">${A.last.score > 0 ? '+' : ''}${A.last.score}</span></span>` : ''}</div>
    <div class="chips" role="group" aria-label="Zaman dilimi">${TFS.map(([v, x]) => `<button class="chip" data-ftf="${v}" aria-pressed="${v === F.tf}">${x}</button>`).join('')}</div>
    <span class="grow"></span>
    <button class="ib" data-zoom="-1" aria-label="Uzaklaş">−</button><button class="ib" data-zoom="1" aria-label="Yakınlaş">+</button><button class="ib" data-zoom="0" aria-label="Son mumlara dön">⟲</button>
    <button class="ib" data-fsclose aria-label="Kapat"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg></button>
  </div>
  <div class="fsind" role="group" aria-label="Göstergeler">${IND.map(([k, n]) => `<button class="chip sm" data-ind="${k}" aria-pressed="${!!S.fsInd[k]}"><i class="sw sw-${k}"></i>${n}</button>`).join('')}</div>
  <div class="fstip" id="ftip">${A ? '' : 'Yükleniyor…'}</div>
  <div class="fschart" id="fsChart"><canvas id="fcv"></canvas></div>
  <div class="fsfoot small">Sürükle: kaydır · iki parmak / tekerlek: yakınlaştır · dokun: mum bilgisi${A?.plan ? ` · Plan: giriş ${px(A.plan.entry)}, SL ${px(A.plan.stop)}, TP ${A.plan.tps.map(x => px(x.price)).join(' / ')}` : ''}</div>`;
  if (!A) return;
  bindChart($('#fcv'), () => S.fs, drawFs, null);
  roMeter.observe($('#fsChart'));
  requestAnimationFrame(drawFs);
}
document.addEventListener('click', e => {
  if (e.target.closest('[data-fsclose]')) closeFs();
  const ft = e.target.closest('[data-ftf]'); if (ft && S.fs) openFs(S.fs.sym, ft.dataset.ftf);
  const ib = e.target.closest('[data-ind]');
  if (ib && S.fs) { const k = ib.dataset.ind; S.fsInd[k] = S.fsInd[k] ? 0 : 1; store.set('fsInd', S.fsInd); ib.setAttribute('aria-pressed', String(!!S.fsInd[k])); drawFs(); }
  const of = e.target.closest('[data-fsopen]'); if (of) { e.preventDefault(); e.stopPropagation(); const [sym, tf] = of.dataset.fsopen.split('|'); openFs(sym, tf); }
}, true);
document.addEventListener('keydown', e => { if (e.key === 'Escape' && S.fs) closeFs(); });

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
    <p class="note">Fonlama oranı (Gate.io vadeli, 8 saatlik) pozitifse long pozisyonlar short'lara ödeme yapar. %0,05'in üzeri kalabalık long (düşüş riski), negatif değerler kalabalık short (sert yükseliş riski) demektir. ${fr.length ? '' : 'Vadeli verisi bu bölgeden alınamadı.'}</p></div>`;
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

/* ---------- fırsatlar ---------- */
S.opp = {}; S.oppTf = store.get('oppTf', 'all'); S.oppAll = store.get('oppAll', false); S.oppBusy = false; S.oppAt = 0;
const OPP_TFS = { all: ['4h', '1d'], '15m': ['15m'], '1h': ['1h'], '4h': ['4h'], '1d': ['1d'] };
async function oppScan() {
  if (S.oppBusy || S.mode === 'connecting') return;
  S.oppBusy = true; if (S.view === 'opp') renderOpp();
  const jobs = []; for (const sym of S.set.watch) for (const tf of OPP_TFS[S.oppTf]) jobs.push([sym, tf]);
  await pool(jobs, 4, async ([sym, tf]) => {
    try {
      const r = S.res[sym];
      const A = r && r.tf === tf && r.A && Date.now() - r.at < 60e3 ? r.A
        : analyzeRows(await klines(sym, tf, LIM), await klines(sym, HTF[tf], HLIM), tf, { funding: S.fund[sym]?.rate });
      S.opp[sym + '|' + tf] = { sym, tf, A };
      if (A !== r?.A) checkAlert(sym, A);
    } catch { }
  });
  S.oppBusy = false; S.oppAt = Date.now();
  if (S.view === 'opp') renderOpp();
  if (S.view === 'panel') renderPanel();
}
const MAX_AGE = 2;
// sinyal kaç mumdur aynı yönde (eşiği ilk geçtiği mum)
function signalAge(A) {
  const side = A.label.side; let i = A.scores.length - 1, n = 0;
  while (i > 0 && A.scores[i] && Math.sign(A.scores[i].score) === side && Math.abs(A.scores[i].score) >= E.TH.normal) { i--; n++; }
  return { bars: n - 1, t: A.k.t[i + 1] };
}
function renderOpp() {
  const want = S.oppAll ? ['sbuy', 'ssell', 'buy', 'sell'] : ['sbuy', 'ssell'];
  const tfs = OPP_TFS[S.oppTf];
  const all = Object.values(S.opp).filter(o => tfs.includes(o.tf) && S.set.watch.includes(o.sym) && o.A.label && want.includes(o.A.label.key) && o.A.plan);
  // geri test yalnız sinyalin oluştuğu anda girer; MAX_AGE mumdan eski sinyale geç girmek test edilmemiş bir işlemdir
  const list = all.filter(o => signalAge(o.A).bars <= MAX_AGE), stale = all.length - list.length;
  list.sort((a, b) => Math.abs(b.A.last.score) - Math.abs(a.A.last.score));
  const nL = list.filter(o => o.A.label.side > 0).length, nS = list.length - nL;
  const chips = [['all', 'Tümü'], ['15m', '15dk'], ['1h', '1s'], ['4h', '4s'], ['1d', '1g']].map(([v, t]) => `<button class="chip" data-otf="${v}" aria-pressed="${S.oppTf === v}">${t}</button>`).join('');
  $('#vOpp').innerHTML = `
  <div class="ohead"><h2>${list.length ? `${list.length} ${S.oppAll ? '' : 'güçlü '}sinyal` : 'Şu an güçlü sinyal yok'}</h2>
    <span class="sub">${nL ? `<b class="up">${nL} long</b>` : ''}${nL && nS ? ' · ' : ''}${nS ? `<b class="dn">${nS} short</b>` : ''}${list.length ? ' · ' : ''}${S.set.watch.length} coin × ${tfs.map(t => TFNAME[t]).join(', ')} tarandı${S.oppBusy ? ' · taranıyor…' : S.oppAt ? ' · ' + ago(S.oppAt) : ''}</span></div>
  <div class="bar"><div class="chips" role="group" aria-label="Periyot">${chips}</div><span class="grow"></span>
    <label class="switch"><input type="checkbox" id="oppAll" ${S.oppAll ? 'checked' : ''}> Normal al/sat sinyallerini de göster</label></div>
  ${OPP_TFS[S.oppTf].some(t => E.FILTER.tf[t] === 'off') ? `<div class="panel" style="border-color:var(--warn)"><b style="color:var(--warn)">15 dk ve 1 saatlik periyotta işlem planı verilmez.</b> 18 coinlik geçmiş testte bu periyotlardaki sinyaller komisyon sonrası zarar ettirdi. 4 saat ya da 1 gün kullan.</div>` : ''}
  ${stale ? `<p class="note">${stale} sinyal ${MAX_AGE} mumdan eski olduğu için gizlendi: fiyat çoktan hareket etmiş olabilir, geç giriş test edilen kurala uymaz.</p>` : ''}
  ${list.length ? `<div class="cards">${list.map(oppCard).join('')}</div>` : `<div class="panel empty">${S.oppBusy && !Object.keys(S.opp).length ? 'Taranıyor…' : `Takip listendeki coinlerde ${S.oppAll ? 'al/sat' : 'güçlü (±60 üzeri)'} sinyal yok. Beklemek de bir pozisyondur; tarama otomatik yenilenir.${S.oppAll ? '' : ' Daha fazla sonuç için yukarıdan normal sinyalleri de açabilirsin.'}`}</div>`}
  <p class="note">Giriş = sinyalin oluştuğu son kapanış. SL son 10 mumun dibi/tepesi ve ATR'ye göre, TP'ler 1,5R / 2,5R / 4R. Miktar, stop olursa bakiyenin %${nf(S.set.riskPct, 1)}'ini kaybedecek şekilde hesaplandı (Ayarlar). Short işlemler vadeli hesap gerektirir. Yatırım tavsiyesi değildir.</p>`;
  for (const s of document.querySelectorAll('#vOpp .ladder svg')) { roMeter.observe(s.parentNode); drawLadder(s); }
}
function oppCard(o) {
  const { A, sym, tf } = o, P = A.plan, L = A.label, long = P.side > 0, t = S.tick[sym], now = t?.c ?? P.entry;
  const age = signalAge(A), moved = (now / P.entry - 1) * 100 * P.side, bt = A.bt;
  const hitTp = long ? now >= P.tps[0].price : now <= P.tps[0].price, hitSl = long ? now <= P.stop : now >= P.stop;
  const lv = [['Giriş', P.entry, null, ''], ['SL', P.stop, (P.stop / P.entry - 1) * 100, 'dn'], ...P.tps.map((x, i) => ['TP' + (i + 1), x.price, (x.price / P.entry - 1) * 100, 'up'])];
  return `<article class="card ${long ? 'long' : 'short'}">
    <div class="ctop"><span class="sym">${esc(base(sym))}</span><span class="side-b ${long ? 'long' : 'short'}">${long ? 'LONG' : 'SHORT'}</span>
      <span class="pill p-${L.key}">${L.text} <span class="num">${A.last.score > 0 ? '+' : ''}${A.last.score}</span></span><span class="sub">${TFNAME[tf]}</span>
      <span style="margin-left:auto" class="num ${moved >= 0 ? 'up' : 'dn'}" title="Girişten bu yana">${px(now)} (${pct(moved, 2)})</span></div>
    <div class="ladder fig" data-fsopen="${esc(sym)}|${tf}" title="Grafiği tam ekran aç"><svg data-ladder="${esc(sym)}|${tf}" role="img" aria-label="${esc(base(sym))} giriş, stop ve hedef seviyeleri"></svg></div>
    <div class="lv">${lv.map(([n, v, d, c]) => `<div><span>${n}</span><b class="num">${px(v)}</b>${d === null ? `<i class="sub">${nf(P.distPct, 2)}% risk</i>` : `<i class="num ${c}">${pct(d)}</i>`}</div>`).join('')}</div>
    ${hitSl ? '<div class="warnline">Fiyat stop seviyesini geçmiş: bu sinyal geçersiz.</div>' : hitTp ? '<div class="warnline">Fiyat TP1\'e ulaşmış: geç giriş riski/ödülü bozar.</div>' : Math.abs(moved) > P.distPct * 0.5 ? '<div class="warnline">Fiyat girişten uzaklaşmış; bu fiyattan girersen risk/ödül değişir.</div>' : ''}
    <div class="cfoot"><span>Sinyal ${age.bars <= 0 ? 'son mumda' : age.bars + ' mum önce'} (${tdate(age.t, tf)}) · Miktar <b class="num">${nf(P.qty, P.qty >= 100 ? 1 : 5)}</b> · Risk <b class="num">${nf(P.riskAmt, 2)} USDT</b> · Geçmiş test: %${nf(bt.winRate, 0)} kazanç, kâr faktörü ${bt.profitFactor === Infinity ? '∞' : nf(bt.profitFactor, 2)}</span>
      <span class="grow"></span><button class="btn" data-copy="${esc(sym)}|${tf}">Kopyala</button><button class="btn" data-open="${esc(sym)}|${tf}">Analiz</button><button class="btn pri" data-fsopen="${esc(sym)}|${tf}">Grafik</button></div>
  </article>`;
}
function drawLadder(s) {
  const o = S.opp[s.dataset.ladder]; if (!o) return;
  const W = s.clientWidth, H = s.clientHeight; if (!W) return;
  const { A } = o, P = A.plan, c = A.k.c.slice(-60), long = P.side > 0;
  const vals = c.concat([P.stop, P.tps[2].price]), mn = Math.min(...vals), mx = Math.max(...vals);
  const lw = W < 420 ? 64 : 84, cx1 = (W - lw) * 0.62, y = v => 8 + (mx - v) / (mx - mn || 1) * (H - 16);
  const pts = c.map((v, i) => `${(i / (c.length - 1) * cx1).toFixed(1)},${y(v).toFixed(1)}`).join(' ');
  const x0 = cx1 + 4, x1 = W - lw;
  const row = (v, col, t, bold) => `<line x1="${x0}" x2="${x1}" y1="${y(v)}" y2="${y(v)}" stroke="${col}" stroke-width="${bold ? 2 : 1}"/><text x="${x1 + 6}" y="${y(v)}" dominant-baseline="middle" font-size="12" fill="${col}" ${bold ? 'font-weight="600"' : ''}>${t}</text>`;
  // etiketlerin çakışmasını önle: hedefler arası yeterli boşluk yoksa yalnız TP1 ve TP3
  const gap = Math.abs(y(P.tps[1].price) - y(P.tps[0].price));
  s.innerHTML = `<rect x="${x0}" y="${Math.min(y(P.entry), y(P.stop))}" width="${x1 - x0}" height="${Math.abs(y(P.stop) - y(P.entry))}" fill="var(--sell)" opacity=".16"/>
    <rect x="${x0}" y="${Math.min(y(P.entry), y(P.tps[2].price))}" width="${x1 - x0}" height="${Math.abs(y(P.tps[2].price) - y(P.entry))}" fill="var(--buy)" opacity=".14"/>
    <polyline points="${pts}" fill="none" stroke="var(--ink)" stroke-width="1.6" stroke-linejoin="round"/>
    <circle cx="${cx1}" cy="${y(c[c.length - 1])}" r="4" fill="var(--ptr)"/>
    ${row(P.stop, 'var(--sell)', 'SL')}${P.tps.map((t, i) => gap < 14 && i === 1 ? '' : row(t.price, 'var(--buy)', 'TP' + (i + 1))).join('')}${row(P.entry, 'var(--ink)', 'Giriş', 1)}`;
}
document.addEventListener('click', async e => {
  const ot = e.target.closest('[data-otf]'); if (ot) { S.oppTf = ot.dataset.otf; store.set('oppTf', S.oppTf); renderOpp(); oppScan(); }
  const op = e.target.closest('[data-open]'); if (op) { const [sym, tf] = op.dataset.open.split('|'); S.dtf = tf; S.sel = null; const h = 'coin-' + sym.toLowerCase(); if (location.hash === '#' + h) route(); else location.hash = h; }
  const cp = e.target.closest('[data-copy]');
  if (cp) {
    const o = S.opp[cp.dataset.copy]; if (!o) return; const P = o.A.plan;
    const txt = `${base(o.sym)}/USDT ${P.side > 0 ? 'LONG' : 'SHORT'} (${TFNAME[o.tf]}, puan ${o.A.last.score})\nGiriş: ${px(P.entry)}\nSL: ${px(P.stop)}\n${P.tps.map((t, i) => `TP${i + 1}: ${px(t.price)}`).join('\n')}\nMiktar: ${nf(P.qty, 5)} · Risk: ${nf(P.riskAmt, 2)} USDT`;
    try { await navigator.clipboard.writeText(txt); cp.textContent = 'Kopyalandı'; } catch { cp.textContent = 'Kopyalanamadı'; }
    setTimeout(() => { cp.textContent = 'Kopyala'; }, 1600);
  }
});
document.addEventListener('change', e => { if (e.target.id === 'oppAll') { S.oppAll = e.target.checked; store.set('oppAll', S.oppAll); renderOpp(); } });

/* ---------- haberler ---------- */
S.news = []; S.newsAt = 0; S.newsErr = '';
const NAMES = { BTC: ['bitcoin'], ETH: ['ethereum', 'ether'], SOL: ['solana'], BNB: ['binance coin'], XRP: ['ripple'], DOGE: ['dogecoin'], ADA: ['cardano'], AVAX: ['avalanche'], LINK: ['chainlink'], SUI: [], TRX: ['tron'], DOT: ['polkadot'], PEPE: [], ARB: ['arbitrum'], OP: ['optimism'], TON: ['toncoin'], SHIB: ['shiba inu'], LTC: ['litecoin'], NEAR: [], APT: ['aptos'] };
const safeUrl = u => /^https?:\/\//i.test(u || '') ? u : '#';
function coinsIn(title) {
  const out = [];
  for (const sym of S.set.watch) {
    const b = base(sym);
    const re = new RegExp(`(^|[^A-Za-z0-9])${b}([^A-Za-z0-9]|$)`);        // büyük harf sembol (ör. SOL, ADA)
    const names = NAMES[b] || [];
    if (re.test(title) || names.some(n => title.toLocaleLowerCase('tr').includes(n))) out.push(sym);
  }
  return out;
}
const FEEDS = [
  ['https://koinbulteni.com/feed', 'Koin Bülteni', 'tr'], ['https://www.coinkolik.com/feed/', 'Coinkolik', 'tr'], ['https://uzmancoin.com/feed/', 'UzmanCoin', 'tr'],
  ['https://tr.investing.com/rss/news_301.rss', 'Investing TR', 'tr'], ['https://www.bitcoinhaber.net/feed', 'Bitcoin Haber', 'tr'], ['https://kriptoparahaber.com/feed/', 'Kripto Para Haber', 'tr'],
  ['https://cointelegraph.com/rss', 'Cointelegraph', 'en'], ['https://decrypt.co/feed', 'Decrypt', 'en'], ['https://www.theblock.co/rss.xml', 'The Block', 'en'],
  ['https://cryptoslate.com/feed/', 'CryptoSlate', 'en'], ['https://www.coindesk.com/arc/outboundfeeds/rss/', 'CoinDesk', 'en']
];
S.newsLang = store.get('newsLang', 'all'); S.newsOk = 0;
const plain = h => { try { return (new DOMParser().parseFromString(String(h || ''), 'text/html').documentElement.textContent || '').replace(/\s+/g, ' ').trim(); } catch { return String(h || ''); } };
async function loadNews(force) {
  if (!force && Date.now() - S.newsAt < 4 * 60e3) return;
  if (S.mode === 'demo') { S.newsErr = 'Önizleme modunda haber gösterilmez; uygulamayı kendi tarayıcında açınca canlı haberler gelir.'; renderNews(); return; }
  S.newsAt = Date.now();
  const items = []; let okN = 0;
  await pool(FEEDS.slice(), 3, async ([url, name, lang]) => {
    try {
      const j = await getJSON('https://api.rss2json.com/v1/api.json?rss_url=' + encodeURIComponent(url), 15000);
      if (j.status !== 'ok') throw new Error(j.message || 'hata');
      okN++;
      for (const x of j.items || []) {
        let t = Date.parse((x.pubDate || '').replace(' ', 'T') + 'Z');
        if (!ok(t)) continue; if (t > Date.now()) t = Date.now();
        items.push({ title: plain(x.title), url: x.link, t, src: name, lang });
      }
    } catch { }
    if (items.length && !S.news.length) { S.news = items.slice().sort((a, b) => b.t - a.t); renderNews(); }
  });
  S.newsOk = okN;
  if (items.length) {
    const seen = new Set();
    S.news = items.filter(x => x.title && !seen.has(x.title.toLowerCase()) && seen.add(x.title.toLowerCase())).sort((a, b) => b.t - a.t).slice(0, 90);
    S.newsErr = okN < FEEDS.length ? `${FEEDS.length} kaynaktan ${okN} tanesine ulaşıldı.` : '';
  } else S.newsErr = 'Haber kaynaklarına şu an ulaşılamıyor. Biraz sonra yenilenecek.';
  renderNews();
}
function newsHtml(limit) {
  const sig = sym => { const r = S.res[sym]; return r?.A?.label ? r.A.label.side : 0; };
  const list = S.news.filter(n => S.newsLang === 'all' || n.lang === S.newsLang).slice(0, limit);
  return `${S.newsErr ? `<p class="small">${esc(S.newsErr)}</p>` : ''}${list.length ? `<div class="news">${list.map(n => {
    const cs = coinsIn(n.title);
    return `<a class="item" href="${esc(safeUrl(n.url))}" target="_blank" rel="noopener noreferrer"><div class="nt">${esc(n.title)}</div>
      <div class="nm"><span>${esc(n.src)}</span><span>· ${ago(n.t)}</span>${cs.map(c => `<span class="tag ${sig(c) > 0 ? 'sb' : sig(c) < 0 ? 'ss' : ''}">${esc(base(c))}</span>`).join('')}</div></a>`;
  }).join('')}</div>` : (S.newsErr ? '' : '<p class="small">Haberler yükleniyor…</p>')}`;
}
function renderNews() {
  const side = $('#newsSide');
  if (side) side.innerHTML = `<div class="panel"><div class="bar" style="margin-bottom:4px"><h2 style="margin:0">Son haberler</h2><span class="grow"></span><a class="small" href="#haberler">Tümü</a></div>${newsHtml(15)}</div>`;
  const langs = [['all', 'Tümü'], ['tr', 'Türkçe'], ['en', 'İngilizce']].map(([v, t]) => `<button class="chip" data-nlang="${v}" aria-pressed="${S.newsLang === v}">${t}</button>`).join('');
  if (side) side.querySelector('.bar').insertAdjacentHTML('afterend', `<div class="chips" style="margin:6px 0 2px">${langs}</div>`);
  if (S.view === 'news') $('#vNews').innerHTML = `<div class="ohead"><h2>Son haberler</h2><span class="sub">${FEEDS.length} kaynak, 5 dakikada bir yenilenir. Etiket rengi o coinin güncel sinyalidir (yeşil al, kırmızı sat).</span></div>
    <div class="bar"><div class="chips" role="group" aria-label="Dil">${langs}</div><span class="grow"></span><button class="btn" data-nrefresh>Yenile</button></div>
    <div class="panel">${newsHtml(90)}</div><p class="note">Kaynaklar: ${FEEDS.map(f => f[1]).join(', ')}. Haberler sinyal puanına dahil edilmez; manşetler fiyata çok hızlı yansır, haberi teyit etmeden işlem yapma.</p>`;
}

document.addEventListener('click', e => {
  const l = e.target.closest('[data-nlang]'); if (l) { S.newsLang = l.dataset.nlang; store.set('newsLang', S.newsLang); renderNews(); }
  if (e.target.closest('[data-nrefresh]')) loadNews(true);
});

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
    <p class="small">Komisyonu borsandaki gerçek oranla gir (ör. vadeli taker %0,06). Pozisyon miktarı komisyon düşülerek hesaplanır; stop olursa kaybın seçtiğin risk kadar olur.</p></div>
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
    <p>Stop, son 10 mumun dibi/tepesi ile ATR'ye göre (1,5–3 ATR arası) belirlenir; hedefler 1,5R, 2,5R ve 4R'dir. Pozisyon büyüklüğü, komisyon dahil stop olursa bakiyenin seçtiğin yüzdesinden fazlasını kaybetmeyeceğin şekilde hesaplanır.</p>
    <p><b>İşlem filtresi:</b> Puan ±30'u geçse bile işlem planı yalnız şu durumda verilir: fiyat ana trend yönünde (long için EMA200 üstünde ve EMA200 yükseliyor, short için tersi), üst zaman dilimi aynı yönü gösteriyor ve komisyon + kayma riskin %15'inden az. 15 dk ve 1 saatlik periyotta işlem planı verilmez: 18 coinlik geçmiş testte bu periyotlardaki sinyaller komisyon sonrası zarar ettirdi. 4 saatlikte filtreli kurallar test edilen 18 coinin 14'ünde kârlıydı. Bu küçük bir avantajdır ve garanti değildir.</p>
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
  if (id === 'autoMin') { S.set.autoMin = +e.target.value; save(); schedule(); }
  if (id === 'notify') {
    S.set.notify = e.target.checked;
    if (S.set.notify && 'Notification' in window && Notification.permission === 'default') { try { await Notification.requestPermission(); } catch { } }
    save(); renderSettings();
  }
});

/* ---------- panel (komuta ekranı) ---------- */
const hm = t => t ? new Date(t).toLocaleTimeString('tr-TR', { hour: '2-digit', minute: '2-digit' }) : '--:--';
const sgn = x => (x > 0 ? '+' : '') + x;
const bot = '<svg class="pbot" viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="7" width="16" height="12" rx="4"/><path d="M12 7V4"/><circle cx="12" cy="3.4" r="1"/><circle cx="9.3" cy="13" r="1.3" class="eye"/><circle cx="14.7" cy="13" r="1.3" class="eye"/></svg>';
function pDone() { return S.set.watch.map(s => ({ s, r: S.res[s] })).filter(x => x.r && x.r.A && x.r.tf === S.set.tf); }
S.pSym = store.get('pSym', null);
function heroPick() {
  const d = pDone(); if (!d.length) return null;
  const picked = S.pSym && d.find(x => x.s === S.pSym); if (picked) return picked;
  const withPlan = d.filter(x => x.r.A.plan);
  const pool_ = withPlan.length ? withPlan : d;
  return pool_.slice().sort((a, b) => Math.abs(b.r.A.last.score) - Math.abs(a.r.A.last.score))[0];
}
function pcard(n, title, sub, body, cls = '') {
  return `<article class="pc ${cls}"><header><span class="pn">${String(n).padStart(2, '0')}</span><b>${title}</b>${bot}</header><p>${sub}</p><div class="pbody">${body}</div></article>`;
}
function pStack() {
  const cx = 180, hw = 138, hh = 30;
  const L = [['SİNYAL', 'Al · Sat · Giriş / SL / TP', '#ff7a3d'], ['PUAN', '10 etken · −100…+100', '#2ee68a'], ['GÖSTERGE', 'EMA · RSI · MACD · ADX · OBV', '#2ee6ff'], ['VERİ', 'Binance · CoinGecko · Gate · F&G', '#9b7bff']];
  const lerp = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
  let g = '';
  L.forEach(([name, sub, c], i) => {
    const y = 52 + i * 50, P = [[cx - hw, y], [cx, y - hh], [cx + hw, y], [cx, y + hh]];
    let grid = '';
    for (let k = 1; k < 6; k++) {
      const t = k / 6, a = lerp(P[0], P[1], t), b = lerp(P[3], P[2], t), c1 = lerp(P[1], P[2], t), d = lerp(P[0], P[3], t);
      grid += `<line x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}"/><line x1="${d[0]}" y1="${d[1]}" x2="${c1[0]}" y2="${c1[1]}"/>`;
    }
    g = `<g class="lay" style="--c:${c};animation-delay:${i * .15}s"><polygon points="${P.map(p => p.join(',')).join(' ')}" fill="${c}" fill-opacity=".13" stroke="${c}" stroke-width="1.4"/>
      <g stroke="${c}" stroke-opacity=".28" stroke-width=".7">${grid}</g>
      <text x="${cx}" y="${y - 2}" text-anchor="middle" fill="${c}" font-size="12.5" font-weight="700" letter-spacing="1.5">${name}</text>
      <text x="${cx}" y="${y + 12}" text-anchor="middle" fill="#b9c2cf" font-size="8.5">${sub}</text></g>` + g;
  });
  const rail = (x, c, up) => `<line x1="${x}" y1="22" x2="${x}" y2="232" stroke="${c}" stroke-width="1" stroke-dasharray="2 4" opacity=".8"/>
    <circle r="2.6" fill="${c}" cx="${x}"><animate attributeName="cy" values="${up ? '232;22' : '22;232'}" dur="3.2s" repeatCount="indefinite"/></circle>`;
  return `<svg viewBox="0 0 360 250" class="stack" role="img" aria-label="Sinyal motoru katmanları: veri, gösterge, puan, sinyal">
    <text x="22" y="14" fill="#2ee6ff" font-size="8" letter-spacing="1">FİYAT ↑</text><text x="338" y="14" text-anchor="end" fill="#ff7a3d" font-size="8" letter-spacing="1">SİNYAL ↑</text>
    ${rail(34, '#2ee6ff', true)}${rail(326, '#ff7a3d', true)}${g}</svg>`;
}
function pFng() {
  const f = S.fng; if (!f) return '<div class="pmute">veri bekleniyor…</div>';
  const c = f.value <= 44 ? 'var(--sell)' : f.value <= 55 ? 'var(--warn)' : 'var(--buy)';
  return `<div class="fngrow"><b class="pbig num" style="color:${c}">${f.value}</b><span class="pk">${esc(f.cls)}</span></div>
    <div class="phist">${f.hist.slice(-24).map(v => `<i style="height:${Math.max(6, v)}%;background:${v <= 44 ? 'var(--sell)' : v <= 55 ? 'var(--warn)' : 'var(--buy)'}"></i>`).join('')}</div>`;
}
function pBars() {
  const d = pDone(); if (!d.length) return '<div class="pmute">taranıyor…</div>';
  return `<div class="pk">PUAN / COIN</div><div class="pbars">${d.map(({ s, r }) => { const v = r.A.last.score; return `<i title="${esc(base(s))} ${sgn(v)}" style="height:${Math.max(6, Math.abs(v))}%;background:${v >= 0 ? '#2e8bff' : 'var(--sell)'}"></i>`; }).join('')}</div>`;
}
function pRegime() {
  const d = pDone(); if (!d.length) return '<div class="pmute">taranıyor…</div>';
  const adx = d.reduce((s, x) => s + (x.r.A.last.adx || 0), 0) / d.length;
  const steps = [['yatay', 0], ['zayıf', 15], ['geçiş', 20], ['trend', 25], ['güçlü', 35]];
  let at = 0; steps.forEach(([, v], i) => { if (adx >= v) at = i; });
  return `<div class="steps">${steps.map(([n], i) => `<span class="${i === at ? 'on' : i < at ? 'past' : ''}"><i></i><em class="${i % 2 ? 'lo' : ''}">${n}</em></span>`).join('')}</div>
    <div class="pk" style="margin-top:4px">ORT. ADX <b class="num">${nf(adx, 1)}</b></div>`;
}
function pHeat() {
  const d = pDone(); if (!d.length) return '<div class="pmute">taranıyor…</div>';
  const N = 14;
  return `<div class="heat" style="grid-template-columns:repeat(${N},1fr)">${d.slice(0, 7).map(({ r }) => {
    const c = r.A.k.c.slice(-(N + 1));
    return c.slice(1).map((v, i) => { const ch = (v / c[i] - 1) * 100, a = Math.min(1, Math.abs(ch) / 1.2); return `<i title="${pct(ch)}" style="background:${ch >= 0 ? `rgba(46,230,138,${.15 + .85 * a})` : `rgba(255,77,94,${.15 + .85 * a})`}"></i>`; }).join('');
  }).join('')}</div>`;
}
function pFunding() {
  const fr = S.set.watch.map(s => ({ s, f: S.fund[s] })).filter(x => x.f).sort((a, b) => Math.abs(b.f.rate) - Math.abs(a.f.rate)).slice(0, 3);
  if (!fr.length) return `<div class="term">&gt; fonlama verisi yok<span class="cur"></span></div>`;
  return `<div class="term">${fr.map(({ s, f }) => `<div>&gt; ${esc(base(s))} <span class="${f.rate > 0.0005 ? 'dn' : f.rate < -0.0003 ? 'up' : ''}">${f.rate >= 0 ? '+' : ''}${nf(f.rate * 100, 4)}%</span></div>`).join('')}<span class="cur"></span></div>`;
}
function pSurface() {
  const d = pDone().slice(0, 9); if (!d.length) return '';
  const cols = 22, W = 220, H = 70;
  const rows = d.map(({ r }) => { const c = r.A.k.c.slice(-cols), mn = Math.min(...c), mx = Math.max(...c); return c.map(v => (v - mn) / (mx - mn || 1) - .5); });
  const P = (ri, ci) => [10 + ci * (150 / (cols - 1)) + ri * 6.5, 22 + ri * 5.2 - rows[ri][ci] * 22];
  let p = '';
  rows.forEach((row, ri) => { p += `<polyline points="${row.map((_, ci) => P(ri, ci).map(v => v.toFixed(1)).join(',')).join(' ')}"/>`; });
  for (let ci = 0; ci < cols; ci++) p += `<polyline points="${rows.map((_, ri) => P(ri, ci).map(v => v.toFixed(1)).join(',')).join(' ')}"/>`;
  return `<svg viewBox="0 0 ${W} ${H}" class="surf" aria-hidden="true"><g fill="none" stroke="#ff6a3d" stroke-width=".7" stroke-opacity=".85">${p}</g></svg>`;
}
function pRadar(h) {
  if (!h) return '<div class="pmute">taranıyor…</div>';
  const A = h.r.A, sc = A.last.score, ang = -90 + sc * 1.8, c = sc >= 0 ? '#2ee68a' : '#ff4d5e';
  return `<div class="radar"><svg viewBox="0 0 60 60" aria-hidden="true"><circle cx="30" cy="30" r="26" fill="none" stroke="#1f3a2c"/><circle cx="30" cy="30" r="15" fill="none" stroke="#1f3a2c"/>
    <g style="transform-origin:30px 30px;transform:rotate(${ang}deg)"><path d="M30 30 L56 30 A26 26 0 0 0 52.5 17 Z" fill="${c}" opacity=".25"/><line x1="30" y1="30" x2="56" y2="30" stroke="${c}" stroke-width="1.5"/></g>
    <circle cx="30" cy="30" r="2" fill="${c}"/></svg>
    <div class="term sm"><div>${esc(base(h.s))} <span style="color:${c}">${sgn(sc)}</span></div><div>uyum %${A.last.agreement}</div><div style="color:${c}">${esc(A.label.text.toLowerCase())}</div></div></div>`;
}
function pEquity(h) {
  if (!h) return '<div class="pmute">taranıyor…</div>';
  const b = h.r.A.bt, cu = b.curve; if (cu.length < 2) return '<div class="pmute">yeterli işlem yok</div>';
  const step = Math.max(1, Math.floor(cu.length / 80)), pts = cu.filter((_, i) => i % step === 0).map(x => x.e);
  const mn = Math.min(...pts), mx = Math.max(...pts), W = 150, H = 54;
  const xy = pts.map((v, i) => `${(i / (pts.length - 1) * W).toFixed(1)},${(4 + (mx - v) / (mx - mn || 1) * (H - 8)).toFixed(1)}`).join(' ');
  const c = b.totalRet >= 0 ? '#2ee68a' : '#ff4d5e';
  return `<div class="eqrow"><svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" aria-hidden="true"><polygon points="0,${H} ${xy} ${W},${H}" fill="${c}" opacity=".12"/><polyline points="${xy}" fill="none" stroke="${c}" stroke-width="1.6" vector-effect="non-scaling-stroke"/></svg>
    <div class="term sm r"><div>KAZANÇ %${nf(b.winRate, 0)}</div><div style="color:${c}">GETİRİ ${pct(b.totalRet, 0)}</div><div>DD %${nf(b.maxDD, 0)}</div></div></div>`;
}
function pNearTp() {
  let best = null;
  for (const o of Object.values(S.opp)) {
    const P = o.A.plan; if (!P || !S.set.watch.includes(o.sym) || !o.A.label || !o.A.label.side) continue;
    const now = S.tick[o.sym]?.c ?? P.entry, pr = (now - P.entry) / (P.tps[0].price - P.entry);
    if (pr < 1 && (!best || pr > best.pr)) best = { o, pr, now };
  }
  if (!best) return '<div class="pmute">aktif fırsat yok</div>';
  const { o, pr } = best, c = o.A.k, n = c.c.length, k0 = n - 7;
  const vals = []; for (let i = k0; i < n; i++) vals.push(c.h[i], c.l[i]); vals.push(o.A.plan.tps[0].price, o.A.plan.stop);
  const mn = Math.min(...vals), mx = Math.max(...vals), y = v => 6 + (mx - v) / (mx - mn || 1) * 40;
  let cs = ''; for (let i = k0; i < n; i++) { const x = 6 + (i - k0) * 15, up = c.c[i] >= c.o[i], col = up ? '#2ee68a' : '#ff4d5e'; cs += `<line x1="${x + 4}" x2="${x + 4}" y1="${y(c.h[i])}" y2="${y(c.l[i])}" stroke="${col}"/><rect x="${x}" y="${Math.min(y(c.o[i]), y(c.c[i]))}" width="8" height="${Math.max(1.5, Math.abs(y(c.o[i]) - y(c.c[i])))}" fill="${col}" rx="1"/>`; }
  const tp = y(o.A.plan.tps[0].price);
  return `<div class="tprow"><svg viewBox="0 0 150 52" preserveAspectRatio="xMinYMid meet" aria-hidden="true"><line x1="0" x2="150" y1="${tp}" y2="${tp}" stroke="#2ee68a" stroke-dasharray="3 3" opacity=".7"/>${cs}
    <circle cx="128" cy="${tp}" r="9" fill="none" stroke="#2ee68a" stroke-width="1.5" class="ping"/><circle cx="128" cy="${tp}" r="3" fill="#2ee68a"/><text x="113" y="${tp - 6}" text-anchor="end" fill="#2ee68a" font-size="7">TP1</text></svg>
    <div class="pk">${esc(base(o.sym))} · ${TFNAME[o.tf]} · %${nf(Math.max(0, pr) * 100, 0)}</div></div>`;
}
function pPipe() {
  const it = [[S.sentAt, 'duyarlılık'], [S.lastScan, 'sinyal taraması'], [S.oppAt, 'fırsat taraması'], [S.newsAt, 'haber akışı']];
  const nx = S.lastScan && S.set.autoMin > 0 ? S.lastScan + S.set.autoMin * 60e3 : 0;
  return `<div class="term sm">${it.map(([t, n]) => `<div class="chk ${t ? 'on' : ''}"><i></i>${hm(t)} ${n}</div>`).join('')}${nx ? `<div class="pmute">sonraki: ${hm(nx)}</div>` : ''}</div>`;
}
function renderPanel() {
  const el = $('#vPanel'); if (!el) return;
  const h = heroPick(), d = pDone(), nb = d.filter(x => x.r.A.label.side > 0).length, ns = d.filter(x => x.r.A.label.side < 0).length;
  const A = h?.r.A, P = A?.plan, now = h ? (S.tick[h.s]?.c ?? h.r.close) : null;
  const tpHit = P ? P.tps.map(t => P.side > 0 ? now >= t.price : now <= t.price) : [];
  const coins = S.set.watch.map(s => { const r = S.res[s], L = r?.A?.label; return `<button class="cav ${L ? 'c-' + L.key : ''} ${h && h.s === s ? 'hot' : ''}" data-pcoin="${esc(s)}" aria-pressed="${S.pSym === s}" title="${esc(base(s))}${L ? ' · ' + L.text + ' ' + sgn(r.A.last.score) : ''}">${esc(base(s).slice(0, 4))}</button>`; }).join('');
  el.innerHTML = `
  <div class="phead">
    <span class="ptag"><i></i>${S.mode === 'live' ? 'CANLI' : S.mode === 'demo' ? 'ÖNİZLEME' : 'BAĞLANIYOR'} · ${S.set.watch.length} COIN · ${TFNAME[S.set.tf].toUpperCase()}</span>
    <h2>SİNYAL MOTORUNUN<br><mark>KOMUTA PANELİ</mark><span class="caret"></span></h2>
  </div>
  <div class="pgrid">
    <div class="pcol left">
      ${pcard(1, 'KORKU & AÇGÖZLÜLÜK', 'Piyasa duygusu, son 24 gün', pFng())}
      ${pcard(2, 'AL / SAT DAĞILIMI', `<span class="up">${nb} al</span> · <span class="dn">${ns} sat</span> · ${d.length - nb - ns} bekle`, pBars())}
      ${pcard(3, 'PİYASA REJİMİ', 'Trend gücü (ADX ortalaması)', pRegime(), 'hl')}
      ${pcard(4, 'ISI HARİTASI', 'Son 14 mum, coin başına', pHeat())}
      ${pcard(5, 'FONLAMA', 'Vadeli, 8 saatlik oran', pFunding())}
    </div>
    <div class="pcol mid">
      <article class="pc stackc"><header><b class="big">SİNYAL KATMANLARI</b><span class="pk">4 katman · hepsi canlı</span></header>${pStack()}
        <div class="term box">$ <span class="cur"></span><div class="pmute">_ son tarama: ${S.lastScan ? ago(S.lastScan) : 'bekleniyor'} · ${d.length}/${S.set.watch.length} coin</div></div></article>
      <article class="pc hero">
        <header><span class="hsym">● ${h ? esc(base(h.s)) : '—'} · ${TFNAME[S.set.tf].toUpperCase()} · ${P ? 'HEDEFLER' : 'İZLEME'}</span>
          ${A ? `<span class="hbadge ${A.label.side > 0 ? 'b' : A.label.side < 0 ? 's' : ''}">${esc(A.label.text.toUpperCase())} ${sgn(A.last.score)}</span>` : ''}</header>
        <div class="hchart" ${h ? `data-fsopen="${esc(h.s)}|${S.set.tf}" title="Grafiği tam ekran aç"` : ''}><svg id="heroSvg" role="img" aria-label="${h ? esc(base(h.s)) + ' mum grafiği ve hedefler' : 'grafik'}"></svg></div>
        <footer>${P ? tpHit.map((x, i) => `<span class="hchip ${x ? 'on' : ''}">${x ? '✓ ' : ''}TP${i + 1}</span>`).join('') : `<span class="hchip">rejim: ${A ? esc(A.last.regime) : '–'}</span>`}
          <span class="grow"></span>${A ? `<span class="eqt">test ${pct(A.bt.totalRet, 0)} ↗</span>` : ''}</footer>
      </article>
    </div>
    <div class="pcol right">
      ${pcard(6, 'PİYASA YÜZEYİ', S.glob ? `Toplam ${big(S.glob.mcap)} · <span class="${S.glob.chg >= 0 ? 'up' : 'dn'}">${pct(S.glob.chg, 1)}</span>` : 'Coinlerin son 22 mumu', pSurface())}
      ${pcard(7, S.pSym && h && h.s === S.pSym ? 'SEÇİLİ COIN' : 'EN GÜÇLÜ SİNYAL', 'Puan ibresi ve etken uyumu', pRadar(h))}
      ${pcard(8, 'GERİ TEST', h ? `${esc(base(h.s))} · ${A.bt.count} işlem` : 'Komisyon ve kayma dahil', pEquity(h))}
      ${pcard(9, 'HEDEFE YAKIN', 'TP1\'e en çok yaklaşan fırsat', pNearTp())}
      ${pcard(10, 'TARAMA AKIŞI', `Her ${S.set.autoMin || '–'} dakikada otomatik`, pPipe())}
    </div>
  </div>
  <div class="pfoot pc"><div class="pk">İZLENEN<br><b class="up">${S.set.watch.length} COIN</b></div><div class="cavs">${coins}</div>${S.pSym ? '<button class="pk r pauto" data-pcoin="">OTOMATİK<br><b>EN GÜÇLÜ</b></button>' : '<div class="pk r">SON KARAR<br><b>SENDE</b></div>'}</div>
  <p class="pdisc">YALNIZCA EĞİTİM AMAÇLI · TEKNİK GÖSTERGE ÖZETİ · YATIRIM TAVSİYESİ DEĞİLDİR</p>`;
  const hc = el.querySelector('.hchart'); if (hc) roMeter.observe(hc);
  drawHero();
}
document.addEventListener('click', e => {
  const c = e.target.closest('[data-pcoin]'); if (!c) return;
  const v = c.dataset.pcoin || null;
  S.pSym = v && v === S.pSym ? null : v; store.set('pSym', S.pSym);
  renderPanel(); document.querySelector('#vPanel .hero')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
  if (S.pSym && !S.res[S.pSym]?.A) scan();
});
function drawHero() {
  const s = $('#heroSvg'); if (!s) return;
  const W = s.clientWidth, H = s.clientHeight; if (!W) return;
  const h = heroPick(); if (!h) { s.innerHTML = `<text x="${W / 2}" y="${H / 2}" text-anchor="middle" fill="#6b7686" font-size="13">taranıyor…</text>`; return; }
  const A = h.r.A, k = A.k, n = k.c.length, N = Math.max(20, Math.min(56, Math.floor((W - 70) / 9))), k0 = n - N, P = A.plan;
  const vals = []; for (let i = k0; i < n; i++) vals.push(k.h[i], k.l[i]);
  if (P) vals.push(P.stop, P.tps[1].price);
  const mn = Math.min(...vals), mx = Math.max(...vals), pr = W - 64, y = v => 14 + (mx - v) / (mx - mn || 1) * (H - 28), cw = pr / N;
  let g = '';
  for (let i = 0; i < 5; i++) g += `<line x1="0" x2="${pr}" y1="${14 + i * (H - 28) / 4}" y2="${14 + i * (H - 28) / 4}" stroke="#1a2a22" stroke-dasharray="2 4"/>`;
  for (let i = k0; i < n; i++) {
    const x = (i - k0) * cw, up = k.c[i] >= k.o[i], c = up ? '#2ee68a' : '#ff4d5e', bw = Math.max(2, cw * .62);
    g += `<line x1="${x + cw / 2}" x2="${x + cw / 2}" y1="${y(k.h[i])}" y2="${y(k.l[i])}" stroke="${c}" stroke-width="1"/><rect x="${x + (cw - bw) / 2}" y="${Math.min(y(k.o[i]), y(k.c[i]))}" width="${bw}" height="${Math.max(1.5, Math.abs(y(k.o[i]) - y(k.c[i])))}" rx="1.2" fill="${c}" style="filter:drop-shadow(0 0 3px ${c}88)"/>`;
  }
  const tag = (v, t, c, dash) => `<line x1="0" x2="${pr}" y1="${y(v)}" y2="${y(v)}" stroke="${c}" stroke-width="1.2" ${dash ? 'stroke-dasharray="7 5"' : ''}/>
    <rect x="${pr + 4}" y="${y(v) - 9}" width="58" height="18" rx="9" fill="#05080a" stroke="${c}"/><text x="${pr + 33}" y="${y(v) + 3.5}" text-anchor="middle" font-size="9.5" fill="${c}" font-family="Geist Mono,monospace">${t}</text>`;
  if (P) { g += tag(P.stop, 'SL', '#ff4d5e', 1) + tag(P.tps[0].price, 'TP1', '#ffd23f', 1) + tag(P.tps[1].price, 'TP2', '#ffd23f', 1) + tag(P.entry, 'GİRİŞ', '#2ee6ff', 0); }
  const last = S.tick[h.s]?.c ?? k.c[n - 1];
  if (last >= mn && last <= mx) g += `<line x1="0" x2="${pr}" y1="${y(last)}" y2="${y(last)}" stroke="#ffffff" stroke-opacity=".25"/><circle cx="${pr - cw / 2}" cy="${y(last)}" r="3" fill="#fff"/>`;
  g += `<text x="${pr}" y="${H - 2}" text-anchor="end" font-size="9" fill="#2ee68a" font-family="Geist Mono,monospace">${px(last)}</text>`;
  s.innerHTML = g;
}

/* ---------- zamanlayıcı, PWA ve başlangıç ---------- */
let timer;
function schedule() { clearInterval(timer); if (S.set.autoMin > 0) timer = setInterval(() => { if (document.visibilityState === 'visible' || S.set.notify) scan(); }, S.set.autoMin * 60e3); }
setInterval(status, 15e3);
addEventListener('resize', () => { renderList(); });
if ('serviceWorker' in navigator && location.protocol === 'https:') { navigator.serviceWorker.register('sw.js').catch(() => { }); }

renderList(); route(); status(); renderNews();
scan().then(() => { connectWS(); schedule(); loadNews(); });
setInterval(() => { if (document.visibilityState === 'visible') loadNews(); }, 5 * 60e3);
}
