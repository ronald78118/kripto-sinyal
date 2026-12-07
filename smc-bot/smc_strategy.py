"""
30 dakikalik FVG + Order Block + Fibonacci golden zone stratejisi.
Bu dosya hem geri testte hem botta AYNEN kullanilir: kurallar tek yerde.

Long kurulumu (short tam tersi):
 1. Trend: 4 saatlikte kapanis > EMA200 ve EMA50 > EMA200.
 2. Yapi kirilimi (BOS): son kesinlesmis tepe (H), bir onceki tepenin ustune cikmis.
 3. Itki bacagi: H'den onceki en dusuk dip (L) -> H. Bacak en az LEG_MIN_ATR x ATR boyunda.
 4. Itki gercek olmali: bacak icinde en az bir yukari FVG (3 mum boslugu).
 5. Order block: itkiden onceki son dusus mumu (L civarinda).
 6. Golden zone: H'den asagi Fibonacci 0.618 - 0.65 bandi. Bir FVG ya da OB
    indirim bolgesiyle (0.5 - 0.786) kesismeli.
 7. Giris: 0.618 seviyesine limit emir. Stop: L'nin STOP_BUF_ATR x ATR altina.
    Hedef: TARGET_R x risk.
 8. Emir iptali: fiyat L'yi kirarsa, H'nin ustune cikarsa ya da EXPIRE_BARS mum dolarsa.
"""
import numpy as np
import pandas as pd

CFG = dict(
    PIVOT_W=3,            # tepe/dip: iki yaninda 3 mum
    LEG_MIN_ATR=3.0,      # itki bacagi en az 3 ATR
    LEG_MAX_BARS=60,      # bacak en fazla 60 mum (30 saat)
    FIB_ENTRY=0.618,      # giris seviyesi
    FIB_ZONE=(0.5, 0.786),  # POI'nin kesismesi gereken indirim bolgesi
    STOP_BUF_ATR=0.2,     # stop L'nin bu kadar ATR altina
    TARGET_R=2.0,
    EXPIRE_BARS=24,       # limit emir 24 mum (12 saat) gecerli
    REQUIRE=("fvg_or_ob"),  # "fvg_or_ob" | "fvg_and_ob" | "fvg" | "ob"
    MIN_STOP_PCT=0.006,   # stop en az %0.6 uzakta olmali (komisyon payi)
    MAX_STOP_PCT=0.05,
)


def ema(x, n):
    return x.ewm(span=n, adjust=False).mean()


def atr(df, n=14):
    prev = df["close"].shift(1)
    tr = pd.concat([df["high"] - df["low"], (df["high"] - prev).abs(), (df["low"] - prev).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False).mean()


def htf_trend(h4):
    """4 saatlik kapanmis mumlar -> her mum icin +1 / -1 / 0."""
    c = h4["close"]
    e50, e200 = ema(c, 50), ema(c, 200)
    t = np.where((c > e200) & (e50 > e200), 1, np.where((c < e200) & (e50 < e200), -1, 0))
    t[:200] = 0
    return pd.Series(t, index=h4.index)


def pivots(h, l, w):
    n = len(h)
    ph, pl = np.zeros(n, bool), np.zeros(n, bool)
    for j in range(w, n - w):
        win_h, win_l = h[j - w:j + w + 1], l[j - w:j + w + 1]
        if h[j] == win_h.max() and (win_h == h[j]).sum() == 1:
            ph[j] = True
        if l[j] == win_l.min() and (win_l == l[j]).sum() == 1:
            pl[j] = True
    return ph, pl


class Prepared:
    """30 dk verisi icin bir kez hesaplanan diziler."""
    def __init__(self, m30, cfg=CFG):
        self.cfg = cfg
        self.o, self.h, self.l, self.c = (m30[k].to_numpy(float) for k in ("open", "high", "low", "close"))
        self.atr = atr(m30).to_numpy()
        self.ph, self.pl = pivots(self.h, self.l, cfg["PIVOT_W"])
        self.ph_idx = np.flatnonzero(self.ph)
        self.pl_idx = np.flatnonzero(self.pl)


def find_setup(P, i, trend):
    """i. mum KAPANDIKTAN sonra gecerli kurulum (limit emir) var mi? Yoksa None."""
    cfg, w = P.cfg, P.cfg["PIVOT_W"]
    if trend == 0 or not np.isfinite(P.atr[i]) or P.atr[i] <= 0:
        return None
    d = trend
    piv = P.ph_idx if d > 0 else P.pl_idx
    conf = piv[piv + w <= i]                  # kesinlesmis pivotlar
    if len(conf) < 2:
        return None
    jh, jprev = conf[-1], conf[-2]
    ext = P.h if d > 0 else P.l              # tepe (long) / dip (short) serisi
    org = P.l if d > 0 else P.h
    H = ext[jh]
    # BOS: son tepe bir oncekini gecmis olmali
    if not (d * (H - ext[jprev]) > 0):
        return None
    # bacak baslangici: jprev..jh arasindaki en uc karsi nokta
    seg = org[jprev:jh + 1]
    jL = jprev + (int(np.argmin(seg)) if d > 0 else int(np.argmax(seg)))
    L = org[jL]
    leg = d * (H - L)
    a = P.atr[jh]
    if leg < cfg["LEG_MIN_ATR"] * a or jh - jL > cfg["LEG_MAX_BARS"] or jh <= jL:
        return None
    # kurulum sonrasi fiyat L'yi kirdiysa ya da H'yi gectiyse gecersiz
    after = slice(jh + 1, i + 1)
    if jh + 1 <= i:
        if d > 0 and (P.l[after].min() <= L or P.h[after].max() > H):
            return None
        if d < 0 and (P.h[after].max() >= L or P.l[after].min() < H):
            return None
    if i - jh > cfg["EXPIRE_BARS"] + w:
        return None
    fib = lambda r: H - d * r * leg
    entry = fib(cfg["FIB_ENTRY"])
    zlo, zhi = sorted((fib(cfg["FIB_ZONE"][0]), fib(cfg["FIB_ZONE"][1])))
    # fiyat zaten giris seviyesine indiyse (kurulum olusmadan) emir yok
    if jh + 1 <= i and (d > 0 and P.l[after].min() <= entry or d < 0 and P.h[after].max() >= entry):
        return None
    # FVG'ler (bacak icinde)
    fvgs = []
    for k in range(jL + 2, jh + 1):
        if d > 0 and P.l[k] > P.h[k - 2]:
            fvgs.append((P.h[k - 2], P.l[k]))
        if d < 0 and P.h[k] < P.l[k - 2]:
            fvgs.append((P.h[k], P.l[k - 2]))
    # order block: itkiden once son ters mum (jL-3 .. jL+2 araliginda)
    ob = None
    for k in range(min(jh, jL + 2), max(0, jL - 3) - 1, -1):
        if d > 0 and P.c[k] < P.o[k] or d < 0 and P.c[k] > P.o[k]:
            ob = (P.l[k], P.h[k])
            break
    hit = lambda z: z is not None and z[0] <= zhi and z[1] >= zlo
    fvg_ok = any(hit(z) for z in fvgs)
    ob_ok = hit(ob)
    req = cfg["REQUIRE"]
    if not fvgs:                              # itki (displacement) yok
        return None
    ok = {"fvg_or_ob": fvg_ok or ob_ok, "fvg_and_ob": fvg_ok and ob_ok, "fvg": fvg_ok, "ob": ob_ok}[req]
    if not ok:
        return None
    stop = L - d * cfg["STOP_BUF_ATR"] * a
    dist = d * (entry - stop)
    if not (cfg["MIN_STOP_PCT"] * entry <= dist <= cfg["MAX_STOP_PCT"] * entry):
        return None
    return dict(side=d, entry=entry, stop=stop, tp=entry + d * cfg["TARGET_R"] * dist, dist=dist,
                H=H, L=L, leg_id=int(jh), expire=int(jh + w + cfg["EXPIRE_BARS"]),
                fvg=fvg_ok, ob=ob_ok)
