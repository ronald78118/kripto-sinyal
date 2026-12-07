/* Kripto Sinyal – hesaplama motoru.
   Saf fonksiyonlar: tarayıcıda window.Engine, Node'da module.exports.
   Tüm hesaplar yalnızca KAPANMIŞ mumlar üzerinde yapılır (sinyal geriye dönük değişmez). */
(function (root) {
  'use strict';
  const N = NaN;
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const ok = x => typeof x === 'number' && isFinite(x);

  /* ---------- indikatörler ---------- */
  function sma(src, p) {
    const out = new Array(src.length).fill(N);
    let sum = 0, cnt = 0;
    for (let i = 0; i < src.length; i++) {
      const x = src[i];
      if (!ok(x)) { sum = 0; cnt = 0; continue; }
      sum += x; cnt++;
      if (cnt > p) { sum -= src[i - p]; cnt = p; }
      if (cnt === p) out[i] = sum / p;
    }
    return out;
  }
  function ema(src, p) {
    const out = new Array(src.length).fill(N);
    const k = 2 / (p + 1);
    let start = src.findIndex(ok);
    if (start < 0 || start + p > src.length) return out;
    let s = 0;
    for (let i = start; i < start + p; i++) s += src[i];
    let prev = s / p;
    out[start + p - 1] = prev;
    for (let i = start + p; i < src.length; i++) { prev = src[i] * k + prev * (1 - k); out[i] = prev; }
    return out;
  }
  // Wilder (RMA) yumuşatma
  function rma(src, p) {
    const out = new Array(src.length).fill(N);
    let start = src.findIndex(ok);
    if (start < 0 || start + p > src.length) return out;
    let s = 0;
    for (let i = start; i < start + p; i++) s += src[i];
    let prev = s / p;
    out[start + p - 1] = prev;
    for (let i = start + p; i < src.length; i++) { prev = (prev * (p - 1) + src[i]) / p; out[i] = prev; }
    return out;
  }
  function rsi(c, p = 14) {
    const g = [N], l = [N];
    for (let i = 1; i < c.length; i++) { const d = c[i] - c[i - 1]; g.push(Math.max(d, 0)); l.push(Math.max(-d, 0)); }
    const ag = rma(g, p), al = rma(l, p);
    return ag.map((x, i) => !ok(x) ? N : al[i] === 0 ? 100 : 100 - 100 / (1 + x / al[i]));
  }
  function macd(c, f = 12, s = 26, sig = 9) {
    const ef = ema(c, f), es = ema(c, s);
    const line = ef.map((x, i) => ok(x) && ok(es[i]) ? x - es[i] : N);
    const signal = ema(line, sig);
    const hist = line.map((x, i) => ok(x) && ok(signal[i]) ? x - signal[i] : N);
    return { line, signal, hist };
  }
  function bollinger(c, p = 20, m = 2) {
    const mid = sma(c, p), up = [], lo = [], pb = [], bw = [];
    for (let i = 0; i < c.length; i++) {
      if (!ok(mid[i])) { up.push(N); lo.push(N); pb.push(N); bw.push(N); continue; }
      let v = 0;
      for (let j = i - p + 1; j <= i; j++) v += (c[j] - mid[i]) ** 2;
      const sd = Math.sqrt(v / p);
      up.push(mid[i] + m * sd); lo.push(mid[i] - m * sd);
      pb.push(sd === 0 ? 0.5 : (c[i] - (mid[i] - m * sd)) / (2 * m * sd));
      bw.push(mid[i] === 0 ? N : (4 * m * sd) / mid[i] / 2);
    }
    return { mid, up, lo, pb, bw };
  }
  function trueRange(h, l, c) {
    return h.map((x, i) => i === 0 ? x - l[i] : Math.max(x - l[i], Math.abs(x - c[i - 1]), Math.abs(l[i] - c[i - 1])));
  }
  function atr(h, l, c, p = 14) { return rma(trueRange(h, l, c), p); }
  function adx(h, l, c, p = 14) {
    const pdm = [N], mdm = [N];
    for (let i = 1; i < h.length; i++) {
      const up = h[i] - h[i - 1], dn = l[i - 1] - l[i];
      pdm.push(up > dn && up > 0 ? up : 0); mdm.push(dn > up && dn > 0 ? dn : 0);
    }
    const tr = trueRange(h, l, c); tr[0] = N;
    const str = rma(tr, p), sp = rma(pdm, p), sm = rma(mdm, p);
    const pdi = sp.map((x, i) => ok(x) && str[i] ? 100 * x / str[i] : N);
    const mdi = sm.map((x, i) => ok(x) && str[i] ? 100 * x / str[i] : N);
    const dx = pdi.map((x, i) => ok(x) && ok(mdi[i]) ? (x + mdi[i] === 0 ? 0 : 100 * Math.abs(x - mdi[i]) / (x + mdi[i])) : N);
    return { adx: rma(dx, p), pdi, mdi };
  }
  function stochRsi(c, rp = 14, sp = 14, kp = 3, dp = 3) {
    const r = rsi(c, rp), raw = new Array(c.length).fill(N);
    for (let i = 0; i < c.length; i++) {
      if (i < sp - 1) continue;
      let mn = Infinity, mx = -Infinity, valid = true;
      for (let j = i - sp + 1; j <= i; j++) { if (!ok(r[j])) { valid = false; break; } mn = Math.min(mn, r[j]); mx = Math.max(mx, r[j]); }
      if (valid) raw[i] = mx === mn ? 50 : 100 * (r[i] - mn) / (mx - mn);
    }
    const k = sma(raw, kp);
    return { k, d: sma(k, dp) };
  }
  function obv(c, v) {
    const out = [0];
    for (let i = 1; i < c.length; i++) out.push(out[i - 1] + (c[i] > c[i - 1] ? v[i] : c[i] < c[i - 1] ? -v[i] : 0));
    return out;
  }
  // Pivotlar: her iki yanda w mum boyunca en düşük/en yüksek. Pivot i, i+w kapandığında kesinleşir.
  function pivots(h, l, w = 3) {
    const lows = [], highs = [];
    for (let i = w; i < h.length - w; i++) {
      let isL = true, isH = true;
      for (let j = i - w; j <= i + w; j++) {
        if (j === i) continue;
        if (l[j] <= l[i]) isL = false;
        if (h[j] >= h[i]) isH = false;
      }
      if (isL) lows.push(i);
      if (isH) highs.push(i);
    }
    return { lows, highs, w };
  }

  function indicators(k) {
    const { o, h, l, c, v } = k;
    const I = {
      o, h, l, c, v,
      ema20: ema(c, 20), ema50: ema(c, 50), ema200: ema(c, 200),
      rsi: rsi(c, 14), macd: macd(c), bb: bollinger(c), atr: atr(h, l, c),
      adx: adx(h, l, c), srsi: stochRsi(c), obv: obv(c, v), volSma: sma(v, 20),
      piv: pivots(h, l, 3)
    };
    I.obvEma = ema(I.obv, 20);
    return I;
  }

  /* ---------- sinyal puanlama ---------- */
  const fmt = (x, d = 2) => ok(x) ? x.toFixed(d) : '–';

  function lastPivotsBefore(list, i, w, n = 2, maxAge = 60) {
    const res = [];
    for (let k = list.length - 1; k >= 0 && res.length < n; k--) {
      const p = list[k];
      if (p + w > i) continue;           // henüz kesinleşmemiş
      if (i - p > maxAge) break;
      res.unshift(p);
    }
    return res;
  }
  function divergence(I, i) {
    const w = I.piv.w;
    const L = lastPivotsBefore(I.piv.lows, i, w), H = lastPivotsBefore(I.piv.highs, i, w);
    if (L.length === 2) {
      const [a, b] = L;
      if (b - a >= 5 && I.l[b] < I.l[a] && I.rsi[b] > I.rsi[a] + 2 && I.rsi[b] < 45 && i - b <= 12) return { vote: 1, text: 'Pozitif uyumsuzluk: fiyat daha düşük dip yaptı, RSI daha yüksek dip yaptı' };
    }
    if (H.length === 2) {
      const [a, b] = H;
      if (b - a >= 5 && I.h[b] > I.h[a] && I.rsi[b] < I.rsi[a] - 2 && I.rsi[b] > 55 && i - b <= 12) return { vote: -1, text: 'Negatif uyumsuzluk: fiyat daha yüksek tepe yaptı, RSI daha düşük tepe yaptı' };
    }
    return null;
  }

  function trendVotes(I, i) {
    const c = I.c[i], e20 = I.ema20[i], e50 = I.ema50[i], e200 = I.ema200[i];
    const out = {};
    if (ok(e200) && ok(I.ema200[i - 10])) {
      const up = e200 > I.ema200[i - 10];
      out.e200 = c > e200 ? (up ? 1 : 0.5) : (up ? -0.5 : -1);
      out.e200t = `Fiyat EMA200'ün ${c > e200 ? 'üstünde' : 'altında'} (%${fmt((c / e200 - 1) * 100, 1)}), EMA200 eğimi ${up ? 'yukarı' : 'aşağı'}`;
    }
    if (ok(e20) && ok(e50) && ok(I.ema20[i - 3]) && ok(I.ema50[i - 3])) {
      const crossUp = I.ema20[i - 3] <= I.ema50[i - 3] && e20 > e50;
      const crossDn = I.ema20[i - 3] >= I.ema50[i - 3] && e20 < e50;
      if (crossUp) { out.ema = 1; out.emat = 'EMA20, EMA50\'yi yukarı kesti (golden cross, son 3 mum)'; }
      else if (crossDn) { out.ema = -1; out.emat = 'EMA20, EMA50\'yi aşağı kesti (death cross, son 3 mum)'; }
      else if (e20 > e50) { out.ema = c > e20 ? 1 : 0.3; out.emat = `EMA20 > EMA50, fiyat EMA20'nin ${c > e20 ? 'üstünde' : 'altında (geri çekilme)'}`; }
      else { out.ema = c < e20 ? -1 : -0.3; out.emat = `EMA20 < EMA50, fiyat EMA20'nin ${c < e20 ? 'altında' : 'üstünde (tepki yükselişi)'}`; }
    }
    const a = I.adx.adx[i], p = I.adx.pdi[i], m = I.adx.mdi[i];
    if (ok(a)) {
      out.adx = a < 20 ? 0 : Math.sign(p - m) * clamp((a - 20) / 20 + 0.5, 0, 1);
      out.adxt = `ADX ${fmt(a, 1)} (${a < 20 ? 'zayıf trend' : a < 40 ? 'trend var' : 'çok güçlü trend'}), +DI ${fmt(p, 1)} / −DI ${fmt(m, 1)}`;
    }
    return out;
  }
  // Üst zaman dilimi için tek sayı: -1..1
  function htfTrend(I, i = I.c.length - 1) {
    const t = trendVotes(I, i);
    const parts = [[t.e200, 2], [t.ema, 1.5], [t.adx, 1.5]].filter(x => ok(x[0]));
    if (!parts.length) return null;
    return parts.reduce((s, x) => s + x[0] * x[1], 0) / parts.reduce((s, x) => s + x[1], 0);
  }

  function scoreAt(I, i, ctx = {}) {
    const F = [];
    const a = I.adx.adx[i];
    if (!ok(a) || !ok(I.ema50[i]) || !ok(I.macd.hist[i - 1]) || !ok(I.atr[i])) return null;
    const t = clamp((a - 18) / 7, 0, 1);               // 0 = yatay piyasa, 1 = trend piyasası
    const regime = a >= 25 ? 'trend' : a < 18 ? 'yatay' : 'geçiş';
    const W = (range, trend) => range + t * (trend - range);
    const add = (key, name, vote, weight, text, group) => F.push({ key, name, vote: clamp(vote, -1, 1), weight, text, group });

    const tv = trendVotes(I, i);
    if (ok(tv.e200)) add('e200', 'Ana trend (EMA200)', tv.e200, W(1, 2), tv.e200t, 'Trend');
    if (ok(tv.ema)) add('ema', 'EMA20/50 dizilimi', tv.ema, W(0.75, 1.5), tv.emat, 'Trend');
    if (ok(tv.adx)) add('adx', 'Trend gücü (ADX/DI)', tv.adx, W(0.5, 1.5), tv.adxt, 'Trend');

    // MACD
    const hs = I.macd.hist, hNow = hs[i], hPrev = hs[i - 1];
    let mv, mt;
    if (hPrev <= 0 && hNow > 0) { mv = 1; mt = 'MACD sinyal çizgisini yukarı kesti'; }
    else if (hPrev >= 0 && hNow < 0) { mv = -1; mt = 'MACD sinyal çizgisini aşağı kesti'; }
    else if (hNow > 0) { mv = hNow >= hPrev ? 1 : 0.4; mt = `MACD histogramı pozitif ve ${hNow >= hPrev ? 'büyüyor' : 'zayıflıyor'}`; }
    else { mv = hNow <= hPrev ? -1 : -0.4; mt = `MACD histogramı negatif ve ${hNow <= hPrev ? 'derinleşiyor' : 'toparlanıyor'}`; }
    add('macd', 'Momentum (MACD)', mv, 1.5, mt, 'Momentum');

    // RSI: trendde momentum, yatayda aşırı alım/satım
    const r = I.rsi[i];
    let rTrend = r > 75 ? 0.2 : r > 55 ? 0.6 : r < 25 ? -0.2 : r < 45 ? -0.6 : 0;
    let rRange = r < 30 ? 1 : r < 40 ? 0.5 : r > 70 ? -1 : r > 60 ? -0.5 : 0;
    add('rsi', 'RSI (14)', rRange + t * (rTrend - rRange), 1.25,
      `RSI ${fmt(r, 1)} – ${r >= 70 ? 'aşırı alım bölgesi' : r <= 30 ? 'aşırı satım bölgesi' : r > 50 ? 'alıcılar baskın' : 'satıcılar baskın'}`, 'Momentum');

    const dv = divergence(I, i);
    if (dv) add('div', 'RSI uyumsuzluğu', dv.vote, 1.25, dv.text, 'Momentum');

    // Stokastik RSI
    const k = I.srsi.k, d = I.srsi.d;
    if (ok(k[i]) && ok(d[i]) && ok(k[i - 1]) && ok(d[i - 1])) {
      let sv = 0, st = `Stoch RSI %K ${fmt(k[i], 0)} / %D ${fmt(d[i], 0)}`;
      if (k[i - 1] <= d[i - 1] && k[i] > d[i] && k[i] < 25) { sv = 1; st += ' – aşırı satımdan yukarı kesişim'; }
      else if (k[i - 1] >= d[i - 1] && k[i] < d[i] && k[i] > 75) { sv = -1; st += ' – aşırı alımdan aşağı kesişim'; }
      else if (k[i] < 20) { sv = 0.4; st += ' – aşırı satım'; }
      else if (k[i] > 80) { sv = -0.4; st += ' – aşırı alım'; }
      add('srsi', 'Stokastik RSI', sv, W(1, 0.5), st, 'Momentum');
    }

    // Bollinger
    const pb = I.bb.pb[i];
    if (ok(pb)) {
      let bv = 0, bt = `Bollinger %B ${fmt(pb, 2)}`;
      // sıkışma kırılımı: son 5 mumda bant genişliği son 120 mumun en dar %20'sinde
      let squeeze = false;
      const bw = I.bb.bw.slice(Math.max(0, i - 120), i + 1).filter(ok).sort((x, y) => x - y);
      if (bw.length > 60) { const th = bw[Math.floor(bw.length * 0.2)]; for (let j = i - 5; j < i; j++) if (I.bb.bw[j] <= th) squeeze = true; }
      if (squeeze && pb > 1) { bv = 1; bt += ' – sıkışmadan yukarı kırılım'; }
      else if (squeeze && pb < 0) { bv = -1; bt += ' – sıkışmadan aşağı kırılım'; }
      else {
        const rv = pb < 0 ? 1 : pb < 0.15 ? 0.6 : pb > 1 ? -1 : pb > 0.85 ? -0.6 : 0;
        bv = rv * (1 - t);                        // ortalamaya dönüş sadece yatay piyasada anlamlı
        bt += pb < 0.15 ? ' – alt banda yakın' : pb > 0.85 ? ' – üst banda yakın' : ' – bant ortasında';
        if (squeeze) bt += ' (sıkışma var, kırılım bekleniyor)';
      }
      add('bb', 'Bollinger bantları', bv, 1, bt, 'Volatilite');
    }

    // Hacim / OBV
    if (ok(I.obvEma[i]) && ok(I.obvEma[i - 10]) && ok(I.volSma[i])) {
      const slope = Math.sign(I.obvEma[i] - I.obvEma[i - 10]);
      const ratio = I.v[i] / I.volSma[i];
      let vv = slope * 0.6, vt = `OBV ${slope > 0 ? 'yükseliyor (birikim)' : 'düşüyor (dağıtım)'}, hacim ortalamanın ${fmt(ratio, 1)} katı`;
      if (ratio > 1.8) { const dir = Math.sign(I.c[i] - I.o[i]); if (dir) { vv = dir; vt += dir > 0 ? ' – yüksek hacimli yükseliş mumu' : ' – yüksek hacimli düşüş mumu'; } }
      add('vol', 'Hacim ve OBV', vv, 1, vt, 'Hacim');
    }

    // Bağlam: üst zaman dilimi ve piyasa duyarlılığı (yalnız son mum için verilir)
    if (ok(ctx.htf)) add('htf', `Üst zaman dilimi (${ctx.htfName || ''})`, ctx.htf, 2,
      `Üst periyotta trend ${ctx.htf > 0.3 ? 'yukarı' : ctx.htf < -0.3 ? 'aşağı' : 'kararsız'} (${fmt(ctx.htf * 100, 0)})`, 'Bağlam');
    if (ok(ctx.fng)) {
      const f = ctx.fng, fv = f <= 20 ? 0.7 : f <= 30 ? 0.3 : f >= 80 ? -0.7 : f >= 70 ? -0.3 : 0;
      if (fv) add('fng', 'Korku & Açgözlülük', fv, 0.75, `Endeks ${f} – ${fv > 0 ? 'aşırı korku genelde dipe yakın olur (karşıt gösterge)' : 'aşırı açgözlülük genelde tepeye yakın olur (karşıt gösterge)'}`, 'Bağlam');
    }
    if (ok(ctx.funding)) {
      const fr = ctx.funding * 100;
      const fv = fr > 0.1 ? -1 : fr > 0.05 ? -0.6 : fr < -0.08 ? 1 : fr < -0.03 ? 0.6 : 0;
      if (fv) add('fund', 'Fonlama oranı', fv, 0.75, `Vadeli fonlama %${fmt(fr, 4)} – ${fv < 0 ? 'kalabalık long pozisyon, tasfiye riski' : 'kalabalık short pozisyon, short squeeze olasılığı'}`, 'Bağlam');
    }

    const sw = F.reduce((s, f) => s + f.weight, 0);
    const raw = F.reduce((s, f) => s + f.weight * f.vote, 0) / sw;
    const score = Math.round(raw * 100);
    const agree = F.reduce((s, f) => s + (Math.sign(f.vote) === Math.sign(raw) && f.vote ? f.weight * Math.abs(f.vote) : 0), 0);
    const total = F.reduce((s, f) => s + f.weight * Math.abs(f.vote), 0);
    return { score, regime, adx: a, factors: F, agreement: total ? Math.round(100 * agree / total) : 0 };
  }

  const TH = { strong: 60, normal: 30 };
  /* İşlem filtresi. 18 coin, 15dk/1s/4s geçmiş verisiyle test edildi: filtresiz sinyaller
     komisyon sonrası zarar ettiriyordu (1s'te işlem başı ≈ −0,12R). Zararın ana kaynakları
     trende karşı işlemler, dar stoplar ve stop mesafesine göre büyük kalan komisyondu. */
  const FILTER = {
    minAtr: 1.5, htfMin: 0.3, maxCostR: 0.15,
    // periyoda göre kural: off = işlem planı verilmez, full = trend + üst periyot + maliyet, light = yalnız maliyet
    // (15dk ve 1s'te filtreyle de kâr çıkmadı; 1g'de haftalık üst periyot filtresi sonucu bozdu)
    tf: { '15m': 'off', '1h': 'off', '4h': 'full', '1d': 'light' }
  };

  // Sinyal işleme dönüşebilir mi? Üç koşulun hepsi sağlanmalı.
  function gate(I, i, side, htf, opt = {}) {
    const reasons = [], mode = FILTER.tf[opt.tf] || 'full';
    const plan = tradePlan(I, i, side, opt);
    if (mode === 'off') reasons.push('Bu periyotta sinyaller 18 coinlik geçmiş testte komisyon sonrası zarar ettirdi; işlem planı verilmez. 4 saatlik periyodu kullan');
    if (mode === 'full') {
      const c = I.c[i], e = I.ema200[i], e10 = I.ema200[i - 10];
      if (!ok(e) || !ok(e10)) reasons.push('EMA200 için yeterli veri yok');
      else if (side > 0 && !(c > e && e > e10)) reasons.push('Ana trend yukarı değil (fiyat EMA200 altında ya da EMA200 düşüyor): trende karşı long açılmaz');
      else if (side < 0 && !(c < e && e < e10)) reasons.push('Ana trend aşağı değil (fiyat EMA200 üstünde ya da EMA200 yükseliyor): trende karşı short açılmaz');
      if (!ok(htf)) reasons.push('Üst zaman dilimi verisi yok');
      else if (Math.sign(htf) !== side || Math.abs(htf) < FILTER.htfMin) reasons.push(`Üst zaman dilimi ${side > 0 ? 'yükselişi' : 'düşüşü'} desteklemiyor (${Math.round(htf * 100)})`);
    }
    if (plan && plan.costR > FILTER.maxCostR) reasons.push(`Stop çok dar: komisyon + kayma riskin %${Math.round(plan.costR * 100)}'ini yiyor (sınır %${FILTER.maxCostR * 100})`);
    return { ok: !reasons.length, reasons, plan };
  }
  function label(score) {
    if (score >= TH.strong) return { key: 'sbuy', text: 'Güçlü al', side: 1 };
    if (score >= TH.normal) return { key: 'buy', text: 'Al', side: 1 };
    if (score <= -TH.strong) return { key: 'ssell', text: 'Güçlü sat', side: -1 };
    if (score <= -TH.normal) return { key: 'sell', text: 'Sat', side: -1 };
    return { key: 'hold', text: 'Bekle', side: 0 };
  }

  /* ---------- işlem planı ---------- */
  function tradePlan(I, i, side, opt = {}) {
    const entry = opt.price || I.c[i], A = I.atr[i];
    if (!ok(A) || !side) return null;
    const look = 10;
    let swing = side > 0 ? Infinity : -Infinity;
    for (let j = Math.max(0, i - look + 1); j <= i; j++) swing = side > 0 ? Math.min(swing, I.l[j]) : Math.max(swing, I.h[j]);
    const structDist = side > 0 ? entry - swing + 0.25 * A : swing - entry + 0.25 * A;
    const dist = clamp(structDist, (opt.minAtr || FILTER.minAtr) * A, Math.max(opt.maxAtr || 3, opt.minAtr || FILTER.minAtr) * A);
    const stop = entry - side * dist;
    const tps = [1.5, 2.5, 4].map(R => ({ R, price: entry + side * R * dist }));
    // en yakın direnç / destek (kesinleşmiş pivotlardan)
    const list = side > 0 ? I.piv.highs : I.piv.lows;
    let level = null;
    for (let k = list.length - 1; k >= 0; k--) {
      const p = list[k]; if (p + I.piv.w > i || i - p > 300) continue;
      const lv = side > 0 ? I.h[p] : I.l[p];
      if (side > 0 ? lv > entry : lv < entry) { if (level === null || Math.abs(lv - entry) < Math.abs(level - entry)) level = lv; }
    }
    const bal = opt.balance || 0, riskPct = opt.riskPct || 1;
    const riskAmt = bal * riskPct / 100;
    // giriş + çıkış komisyonu ve kayma: stop olursa kayıp = miktar × (stop mesafesi + maliyet)
    const cost = 2 * ((opt.feePct ?? 0.1) + (opt.slipPct ?? 0.05)) / 100 * entry;
    const qty = dist > 0 ? riskAmt / (dist + cost) : 0;
    const notional = qty * entry;
    return {
      side, entry, stop, dist, distPct: dist / entry * 100, atr: A, atrPct: A / entry * 100, tps, level,
      levelR: level === null ? null : Math.abs(level - entry) / dist,
      riskAmt, qty, notional, leverage: bal ? notional / bal : 0, costR: dist > 0 ? cost / dist : Infinity
    };
  }

  /* ---------- geriye dönük test ---------- */
  function backtest(I, scores, opt = {}) {
    const fee = (opt.feePct ?? 0.1) / 100, slip = (opt.slipPct ?? 0.05) / 100;
    const tpR = opt.tpR ?? 2, allowShort = opt.shorts !== false, th = opt.threshold ?? TH.normal;
    const htf = opt.htf || [];
    // işlem planı kapalı periyotlarda test, kuralların tam filtreli hâlini gösterir (ne kadar zayıf kaldığı görünsün)
    const gopt = FILTER.tf[opt.tf] === 'off' ? Object.assign({}, opt, { tf: null }) : opt;
    const n = I.c.length, trades = [];
    let pos = null, eq = 1, peak = 1, maxDD = 0;
    const curve = [];
    const close = (j, px, why) => {
      const ex = px * (1 - pos.side * slip);
      const ret = pos.side * (ex / pos.entry - 1) - 2 * fee;
      const R = (pos.side * (ex - pos.entry)) / pos.dist - (2 * fee * pos.entry) / pos.dist;
      eq *= 1 + ret;
      trades.push({ side: pos.side, iIn: pos.i, iOut: j, entry: pos.entry, exit: ex, ret, R, why });
      pos = null;
    };
    let start = -1;
    for (let i = 1; i < n - 1; i++) {
      const s = scores[i], sp = scores[i - 1];
      if (s && start < 0) start = i;
      // açık pozisyonu sonraki mumun içinde yönet
      if (pos && pos.i <= i) {
        const hi = I.h[i], lo = I.l[i];
        if (pos.side > 0) {
          if (lo <= pos.stop) close(i, Math.min(pos.stop, I.o[i]), 'stop');
          else if (hi >= pos.tp) close(i, Math.max(pos.tp, I.o[i]), 'hedef');
        } else {
          if (hi >= pos.stop) close(i, Math.max(pos.stop, I.o[i]), 'stop');
          else if (lo <= pos.tp) close(i, Math.min(pos.tp, I.o[i]), 'hedef');
        }
        if (pos && s && Math.sign(s.score) === -pos.side && Math.abs(s.score) >= th) close(i + 1, I.o[i + 1], 'ters sinyal');
      }
      if (!pos && s && sp) {
        const up = s.score >= th && sp.score < th, dn = s.score <= -th && sp.score > -th;
        const side = up ? 1 : (dn && allowShort) ? -1 : 0;
        if (side) {
          const g = gate(I, i, side, htf[i], gopt), plan = g.ok ? g.plan : null;
          if (plan) {
            const entry = I.o[i + 1] * (1 + side * slip);
            const dist = plan.dist;
            pos = { side, i: i + 1, entry, dist, stop: entry - side * dist, tp: entry + side * tpR * dist };
          }
        }
      }
      if (start >= 0) {
        const open = pos ? pos.side * (I.c[i] / pos.entry - 1) : 0;
        const e = eq * (1 + open);
        peak = Math.max(peak, e); maxDD = Math.max(maxDD, 1 - e / peak);
        curve.push({ i, e });
      }
    }
    if (pos) close(n - 1, I.c[n - 1], 'açık (son fiyat)');
    const wins = trades.filter(t => t.ret > 0), losses = trades.filter(t => t.ret <= 0);
    const gw = wins.reduce((s, t) => s + t.ret, 0), gl = -losses.reduce((s, t) => s + t.ret, 0);
    return {
      trades, curve,
      count: trades.length,
      winRate: trades.length ? wins.length / trades.length * 100 : 0,
      avgR: trades.length ? trades.reduce((s, t) => s + t.R, 0) / trades.length : 0,
      profitFactor: gl > 0 ? gw / gl : (gw > 0 ? Infinity : 0),
      totalRet: (eq - 1) * 100,
      maxDD: maxDD * 100,
      buyHold: start >= 0 ? (I.c[n - 1] / I.c[start] - 1) * 100 : 0,
      avgBars: trades.length ? trades.reduce((s, t) => s + (t.iOut - t.iIn), 0) / trades.length : 0,
      startIndex: start
    };
  }

  /* ---------- üst zaman dilimi serisi ---------- */
  // Her alt periyot mumu için, o mum kapandığında KAPANMIŞ olan son üst periyot mumunun trendi
  function htfSeries(k, hk) {
    const n = k.c.length, out = new Array(n).fill(N);
    if (!hk || !hk.c || !hk.c.length || !k.closeT || !hk.closeT) return out;
    const HI = indicators(hk), m = hk.c.length, hv = new Array(m).fill(N);
    for (let j = 0; j < m; j++) { const v = htfTrend(HI, j); if (ok(v)) hv[j] = v; }
    let j = -1;
    for (let i = 0; i < n; i++) { while (j + 1 < m && hk.closeT[j + 1] <= k.closeT[i]) j++; if (j >= 0) out[i] = hv[j]; }
    return out;
  }

  /* ---------- tek çağrıda analiz ---------- */
  function analyze(k, opt = {}) {
    const I = indicators(k);
    const n = I.c.length;
    const htf = opt.htfK ? htfSeries(k, opt.htfK) : new Array(n).fill(N);
    const ctx = Object.assign({}, opt.ctx || {});
    if (!ok(ctx.htf) && ok(htf[n - 1])) ctx.htf = htf[n - 1];
    const scores = new Array(n).fill(null);
    for (let i = 210; i < n; i++) scores[i] = scoreAt(I, i, ok(htf[i]) ? { htf: htf[i], htfName: ctx.htfName } : {});
    const last = scoreAt(I, n - 1, ctx) || scores[n - 1];
    let lab = last ? label(last.score) : null, plan = null;
    if (lab && lab.side) {
      const g = gate(I, n - 1, lab.side, ctx.htf, opt);
      if (g.ok) plan = g.plan;
      else lab = { key: 'hold', text: 'Bekle', side: 0, blocked: { side: lab.side, text: lab.text, reasons: g.reasons } };
    }
    const bt = backtest(I, scores, Object.assign({}, opt, { htf }));
    return { I, scores, last, label: lab, plan, bt, htf };
  }

  // Binance kline dizisini sütunlara çevir; açık (kapanmamış) mumu at
  function fromBinance(rows, dropOpen = true, now = Date.now()) {
    const r = dropOpen && rows.length && rows[rows.length - 1][6] > now ? rows.slice(0, -1) : rows;
    return {
      t: r.map(x => x[0]), o: r.map(x => +x[1]), h: r.map(x => +x[2]), l: r.map(x => +x[3]),
      c: r.map(x => +x[4]), v: r.map(x => +x[5]), closeT: r.map(x => x[6])
    };
  }

  const Engine = { sma, ema, rma, rsi, macd, bollinger, atr, adx, stochRsi, obv, pivots, indicators, scoreAt, htfTrend, htfSeries, label, gate, tradePlan, backtest, analyze, fromBinance, TH, FILTER };
  if (typeof module !== 'undefined' && module.exports) module.exports = Engine; else root.Engine = Engine;
})(typeof window !== 'undefined' ? window : globalThis);
