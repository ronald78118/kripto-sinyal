"""
4 saatlik trend stratejisi - kripto-sinyal uygulamasindaki engine.js'in birebir Python karsiligi.
Puan (-100..+100) 10 teknik etken + ust zaman dilimi (1 gun) trendinden hesaplanir.
Islem yalniz su durumda acilir:
  - puan +30'u yukari kesti (long) ya da -30'u asagi kesti (short)
  - fiyat ana trend yonunde: long icin kapanis > EMA200 ve EMA200 yukseliyor (short tersi)
  - 1 gunluk trend ayni yonde ve en az 0.3 gucunde
  - komisyon + kayma riskin %15'inden az
Stop: son 10 mumun dibi/tepesi + 0.25 ATR, 1.5-3 ATR arasinda. Hedef: 2R. Ters sinyalde cikis.
"""
import math
import numpy as np

N = np.nan
TH_NORMAL, TH_STRONG = 30, 60
FILTER = dict(minAtr=1.5, maxAtr=3.0, htfMin=0.3, maxCostR=0.15)


def ok(x):
    return x is not None and isinstance(x, (int, float, np.floating)) and math.isfinite(x)


def clamp(x, a, b):
    return max(a, min(b, x))


def sign(x):
    return int(x > 0) - int(x < 0)


def js_round(x):
    return math.floor(x + 0.5)


# ---------------- indikatorler (engine.js ile ayni) ----------------
def sma(src, p):
    out = np.full(len(src), N)
    s = 0.0
    cnt = 0
    for i, x in enumerate(src):
        if not ok(x):
            s = 0.0
            cnt = 0
            continue
        s += x
        cnt += 1
        if cnt > p:
            s -= src[i - p]
            cnt = p
        if cnt == p:
            out[i] = s / p
    return out


def _first_ok(src):
    for i, x in enumerate(src):
        if ok(x):
            return i
    return -1


def ema(src, p):
    out = np.full(len(src), N)
    k = 2 / (p + 1)
    start = _first_ok(src)
    if start < 0 or start + p > len(src):
        return out
    prev = sum(src[start:start + p]) / p
    out[start + p - 1] = prev
    for i in range(start + p, len(src)):
        prev = src[i] * k + prev * (1 - k)
        out[i] = prev
    return out


def rma(src, p):
    out = np.full(len(src), N)
    start = _first_ok(src)
    if start < 0 or start + p > len(src):
        return out
    prev = sum(src[start:start + p]) / p
    out[start + p - 1] = prev
    for i in range(start + p, len(src)):
        prev = (prev * (p - 1) + src[i]) / p
        out[i] = prev
    return out


def rsi(c, p=14):
    g, l = [N], [N]
    for i in range(1, len(c)):
        d = c[i] - c[i - 1]
        g.append(max(d, 0.0))
        l.append(max(-d, 0.0))
    ag, al = rma(g, p), rma(l, p)
    out = np.full(len(c), N)
    for i in range(len(c)):
        if not ok(ag[i]):
            continue
        out[i] = 100.0 if al[i] == 0 else 100 - 100 / (1 + ag[i] / al[i])
    return out


def macd(c, f=12, s=26, sig=9):
    ef, es = ema(c, f), ema(c, s)
    line = np.array([ef[i] - es[i] if ok(ef[i]) and ok(es[i]) else N for i in range(len(c))])
    signal = ema(line, sig)
    hist = np.array([line[i] - signal[i] if ok(line[i]) and ok(signal[i]) else N for i in range(len(c))])
    return line, signal, hist


def bollinger(c, p=20, m=2):
    mid = sma(c, p)
    n = len(c)
    pb, bw = np.full(n, N), np.full(n, N)
    for i in range(n):
        if not ok(mid[i]):
            continue
        v = sum((c[j] - mid[i]) ** 2 for j in range(i - p + 1, i + 1))
        sd = math.sqrt(v / p)
        pb[i] = 0.5 if sd == 0 else (c[i] - (mid[i] - m * sd)) / (2 * m * sd)
        bw[i] = N if mid[i] == 0 else (4 * m * sd) / mid[i] / 2
    return pb, bw


def true_range(h, l, c):
    return np.array([h[0] - l[0]] + [max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1])) for i in range(1, len(h))])


def atr(h, l, c, p=14):
    return rma(true_range(h, l, c), p)


def adx(h, l, c, p=14):
    pdm, mdm = [N], [N]
    for i in range(1, len(h)):
        up, dn = h[i] - h[i - 1], l[i - 1] - l[i]
        pdm.append(up if up > dn and up > 0 else 0.0)
        mdm.append(dn if dn > up and dn > 0 else 0.0)
    tr = true_range(h, l, c).astype(float)
    tr[0] = N
    st, sp, sm = rma(tr, p), rma(pdm, p), rma(mdm, p)
    n = len(h)
    pdi = np.array([100 * sp[i] / st[i] if ok(sp[i]) and ok(st[i]) and st[i] else N for i in range(n)])
    mdi = np.array([100 * sm[i] / st[i] if ok(sm[i]) and ok(st[i]) and st[i] else N for i in range(n)])
    dx = np.array([(0.0 if pdi[i] + mdi[i] == 0 else 100 * abs(pdi[i] - mdi[i]) / (pdi[i] + mdi[i]))
                   if ok(pdi[i]) and ok(mdi[i]) else N for i in range(n)])
    return rma(dx, p), pdi, mdi


def stoch_rsi(c, rp=14, sp=14, kp=3, dp=3):
    r = rsi(c, rp)
    raw = np.full(len(c), N)
    for i in range(sp - 1, len(c)):
        w = r[i - sp + 1:i + 1]
        if not all(ok(x) for x in w):
            continue
        mn, mx = min(w), max(w)
        raw[i] = 50.0 if mx == mn else 100 * (r[i] - mn) / (mx - mn)
    k = sma(raw, kp)
    return k, sma(k, dp)


def obv(c, v):
    out = [0.0]
    for i in range(1, len(c)):
        out.append(out[-1] + (v[i] if c[i] > c[i - 1] else -v[i] if c[i] < c[i - 1] else 0.0))
    return np.array(out)


def pivots(h, l, w=3):
    lows, highs = [], []
    for i in range(w, len(h) - w):
        is_l = is_h = True
        for j in range(i - w, i + w + 1):
            if j == i:
                continue
            if l[j] <= l[i]:
                is_l = False
            if h[j] >= h[i]:
                is_h = False
        if is_l:
            lows.append(i)
        if is_h:
            highs.append(i)
    return lows, highs


class Ind:
    """Bir mum serisinin tum indikatorleri. k: dict o,h,l,c,v (listeler)."""
    def __init__(self, k):
        self.o, self.h, self.l, self.c, self.v = (np.asarray(k[x], float) for x in "ohlcv")
        c, h, l, v = self.c, self.h, self.l, self.v
        self.ema20, self.ema50, self.ema200 = ema(c, 20), ema(c, 50), ema(c, 200)
        self.rsi = rsi(c, 14)
        _, _, self.hist = macd(c)
        self.pb, self.bw = bollinger(c)
        self.atr = atr(h, l, c)
        self.adx, self.pdi, self.mdi = adx(h, l, c)
        self.k, self.d = stoch_rsi(c)
        self.obv = obv(c, v)
        self.vol_sma = sma(v, 20)
        self.piv_lows, self.piv_highs = pivots(h, l, 3)
        self.w = 3
        self.obv_ema = ema(self.obv, 20)


# ---------------- puanlama ----------------
def _last_pivots_before(lst, i, w, n=2, max_age=60):
    res = []
    for p in reversed(lst):
        if len(res) >= n:
            break
        if p + w > i:
            continue
        if i - p > max_age:
            break
        res.insert(0, p)
    return res


def divergence(I, i):
    L = _last_pivots_before(I.piv_lows, i, I.w)
    H = _last_pivots_before(I.piv_highs, i, I.w)
    if len(L) == 2:
        a, b = L
        if b - a >= 5 and I.l[b] < I.l[a] and I.rsi[b] > I.rsi[a] + 2 and I.rsi[b] < 45 and i - b <= 12:
            return 1
    if len(H) == 2:
        a, b = H
        if b - a >= 5 and I.h[b] > I.h[a] and I.rsi[b] < I.rsi[a] - 2 and I.rsi[b] > 55 and i - b <= 12:
            return -1
    return None


def trend_votes(I, i):
    c, e20, e50, e200 = I.c[i], I.ema20[i], I.ema50[i], I.ema200[i]
    out = {}
    if ok(e200) and i >= 10 and ok(I.ema200[i - 10]):
        up = e200 > I.ema200[i - 10]
        out["e200"] = (1 if up else 0.5) if c > e200 else (-0.5 if up else -1)
    if ok(e20) and ok(e50) and i >= 3 and ok(I.ema20[i - 3]) and ok(I.ema50[i - 3]):
        cross_up = I.ema20[i - 3] <= I.ema50[i - 3] and e20 > e50
        cross_dn = I.ema20[i - 3] >= I.ema50[i - 3] and e20 < e50
        if cross_up:
            out["ema"] = 1
        elif cross_dn:
            out["ema"] = -1
        elif e20 > e50:
            out["ema"] = 1 if c > e20 else 0.3
        else:
            out["ema"] = -1 if c < e20 else -0.3
    a, p, m = I.adx[i], I.pdi[i], I.mdi[i]
    if ok(a):
        out["adx"] = 0 if a < 20 else sign(p - m) * clamp((a - 20) / 20 + 0.5, 0, 1)
    return out


def htf_trend(I, i):
    t = trend_votes(I, i)
    parts = [(t[k], wt) for k, wt in (("e200", 2), ("ema", 1.5), ("adx", 1.5)) if k in t and ok(t[k])]
    if not parts:
        return N
    return sum(v * wt for v, wt in parts) / sum(wt for _, wt in parts)


def score_at(I, i, htf=N):
    a = I.adx[i]
    if not ok(a) or not ok(I.ema50[i]) or not ok(I.hist[i - 1]) or not ok(I.atr[i]):
        return None
    t = clamp((a - 18) / 7, 0, 1)
    W = lambda rng, tr: rng + t * (tr - rng)
    F = []
    add = lambda vote, weight: F.append((clamp(vote, -1, 1) if ok(vote) else vote, weight))
    tv = trend_votes(I, i)
    if "e200" in tv:
        add(tv["e200"], W(1, 2))
    if "ema" in tv:
        add(tv["ema"], W(0.75, 1.5))
    if "adx" in tv and ok(tv["adx"]):
        add(tv["adx"], W(0.5, 1.5))
    h_now, h_prev = I.hist[i], I.hist[i - 1]
    if h_prev <= 0 and h_now > 0:
        mv = 1
    elif h_prev >= 0 and h_now < 0:
        mv = -1
    elif h_now > 0:
        mv = 1 if h_now >= h_prev else 0.4
    else:
        mv = -1 if h_now <= h_prev else -0.4
    add(mv, 1.5)
    r = I.rsi[i]
    r_trend = 0.2 if r > 75 else 0.6 if r > 55 else -0.2 if r < 25 else -0.6 if r < 45 else 0
    r_range = 1 if r < 30 else 0.5 if r < 40 else -1 if r > 70 else -0.5 if r > 60 else 0
    add(r_range + t * (r_trend - r_range), 1.25)
    dv = divergence(I, i)
    if dv:
        add(dv, 1.25)
    k, d = I.k, I.d
    if ok(k[i]) and ok(d[i]) and ok(k[i - 1]) and ok(d[i - 1]):
        if k[i - 1] <= d[i - 1] and k[i] > d[i] and k[i] < 25:
            sv = 1
        elif k[i - 1] >= d[i - 1] and k[i] < d[i] and k[i] > 75:
            sv = -1
        elif k[i] < 20:
            sv = 0.4
        elif k[i] > 80:
            sv = -0.4
        else:
            sv = 0
        add(sv, W(1, 0.5))
    pb = I.pb[i]
    if ok(pb):
        squeeze = False
        bw = sorted(x for x in I.bw[max(0, i - 120):i + 1] if ok(x))
        if len(bw) > 60:
            th = bw[int(math.floor(len(bw) * 0.2))]
            for j in range(i - 5, i):
                if ok(I.bw[j]) and I.bw[j] <= th:
                    squeeze = True
        if squeeze and pb > 1:
            bv = 1
        elif squeeze and pb < 0:
            bv = -1
        else:
            rv = 1 if pb < 0 else 0.6 if pb < 0.15 else -1 if pb > 1 else -0.6 if pb > 0.85 else 0
            bv = rv * (1 - t)
        add(bv, 1)
    if i >= 10 and ok(I.obv_ema[i]) and ok(I.obv_ema[i - 10]) and ok(I.vol_sma[i]):
        slope = sign(I.obv_ema[i] - I.obv_ema[i - 10])
        ratio = I.v[i] / I.vol_sma[i] if I.vol_sma[i] else math.inf
        vv = slope * 0.6
        if ratio > 1.8:
            dr = sign(I.c[i] - I.o[i])
            if dr:
                vv = dr
        add(vv, 1)
    if ok(htf):
        add(htf, 2)
    sw = sum(wt for _, wt in F)
    raw = sum(wt * v for v, wt in F) / sw
    return js_round(raw * 100)


def label(score):
    if score is None:
        return 0
    if score >= TH_NORMAL:
        return 1
    if score <= -TH_NORMAL:
        return -1
    return 0


# ---------------- islem plani ve filtre ----------------
def trade_plan(I, i, side, fee_pct=0.1, slip_pct=0.05, entry=None):
    entry = I.c[i] if entry is None else entry
    A = I.atr[i]
    if not ok(A) or not side:
        return None
    lo = max(0, i - 9)
    swing = min(I.l[lo:i + 1]) if side > 0 else max(I.h[lo:i + 1])
    struct = (entry - swing + 0.25 * A) if side > 0 else (swing - entry + 0.25 * A)
    dist = clamp(struct, FILTER["minAtr"] * A, max(FILTER["maxAtr"], FILTER["minAtr"]) * A)
    cost = 2 * (fee_pct + slip_pct) / 100 * entry
    return dict(side=side, entry=entry, dist=dist, stop=entry - side * dist,
                cost_r=cost / dist if dist > 0 else math.inf, cost_unit=cost)


def gate(I, i, side, htf, fee_pct=0.1, slip_pct=0.05):
    reasons = []
    plan = trade_plan(I, i, side, fee_pct, slip_pct)
    c, e = I.c[i], I.ema200[i]
    e10 = I.ema200[i - 10] if i >= 10 else N
    if not ok(e) or not ok(e10):
        reasons.append("EMA200 verisi yok")
    elif side > 0 and not (c > e and e > e10):
        reasons.append("ana trend yukari degil")
    elif side < 0 and not (c < e and e < e10):
        reasons.append("ana trend asagi degil")
    if not ok(htf):
        reasons.append("ust periyot verisi yok")
    elif sign(htf) != side or abs(htf) < FILTER["htfMin"]:
        reasons.append(f"ust periyot desteklemiyor ({htf:+.2f})")
    if plan and plan["cost_r"] > FILTER["maxCostR"]:
        reasons.append(f"stop dar, maliyet riskin %{plan['cost_r']*100:.0f}'i")
    return (not reasons), reasons, plan


def htf_series(ltf_close_t, htf_k):
    """Her alt periyot mumu icin, o mum kapandiginda kapanmis son ust periyot mumunun trendi."""
    HI = Ind(htf_k)
    hv = [htf_trend(HI, j) for j in range(len(HI.c))]
    hct = htf_k["closeT"]
    out = np.full(len(ltf_close_t), N)
    j = -1
    for i, t in enumerate(ltf_close_t):
        while j + 1 < len(hct) and hct[j + 1] <= t:
            j += 1
        if j >= 0:
            out[i] = hv[j]
    return out


def scores_for(I, htf):
    n = len(I.c)
    return [score_at(I, i, htf[i] if ok(htf[i]) else N) if i >= 210 else None for i in range(n)]


def backtest(I, scores, htf, fee_pct=0.1, slip_pct=0.05, tp_r=2.0, th=TH_NORMAL):
    fee, slip = fee_pct / 100, slip_pct / 100
    n = len(I.c)
    trades, pos = [], None

    def close(j, px, why):
        nonlocal pos
        ex = px * (1 - pos["side"] * slip)
        R = pos["side"] * (ex - pos["entry"]) / pos["dist"] - 2 * fee * pos["entry"] / pos["dist"]
        trades.append(dict(side=pos["side"], i_in=pos["i"], i_out=j, entry=pos["entry"], exit=ex, R=R, why=why))
        pos = None

    for i in range(1, n - 1):
        s, sp = scores[i], scores[i - 1]
        if pos and pos["i"] <= i:
            hi, lo = I.h[i], I.l[i]
            if pos["side"] > 0:
                if lo <= pos["stop"]:
                    close(i, min(pos["stop"], I.o[i]), "stop")
                elif hi >= pos["tp"]:
                    close(i, max(pos["tp"], I.o[i]), "hedef")
            else:
                if hi >= pos["stop"]:
                    close(i, max(pos["stop"], I.o[i]), "stop")
                elif lo <= pos["tp"]:
                    close(i, min(pos["tp"], I.o[i]), "hedef")
            if pos and s is not None and sign(s) == -pos["side"] and abs(s) >= th:
                close(i + 1, I.o[i + 1], "ters sinyal")
        if not pos and s is not None and sp is not None:
            side = 1 if (s >= th and sp < th) else -1 if (s <= -th and sp > -th) else 0
            if side:
                okk, _, plan = gate(I, i, side, htf[i], fee_pct, slip_pct)
                if okk and plan:
                    entry = I.o[i + 1] * (1 + side * slip)
                    pos = dict(side=side, i=i + 1, entry=entry, dist=plan["dist"], stop=entry - side * plan["dist"],
                               tp=entry + side * tp_r * plan["dist"])
    if pos:
        close(n - 1, I.c[n - 1], "acik (son fiyat)")
    return trades
