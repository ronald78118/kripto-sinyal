#!/usr/bin/env python3
"""
Trend botu - 4 saatlik, Bybit DEMO. Kurallar trend_engine.py dosyasinda
(kripto-sinyal uygulamasinin engine.js'i ile birebir ayni, islem islem karsilastirildi).

.env (ayni klasorde): BYBIT_API_KEY / API_KEY, BYBIT_API_SECRET / API_SECRET,
  TELEGRAM_TOKEN / TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID / CHAT_ID,
  BYBIT_DEMO=true  (false yazilmadikca DEMO calisir)

Kontrol:  python3 trend_bot.py --check
Calistir: python3 trend_bot.py
"""
import json, math, os, sys, time, traceback
from datetime import datetime, timedelta, timezone

import requests
from dotenv import load_dotenv
from pybit.unified_trading import HTTP

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import trend_engine as T

load_dotenv(os.path.join(HERE, ".env"))


def env(*names, default=""):
    for n in names:
        v = os.getenv(n)
        if v:
            return v.strip()
    return default


API_KEY = env("BYBIT_API_KEY", "API_KEY")
API_SECRET = env("BYBIT_API_SECRET", "API_SECRET")
TG_TOKEN = env("TELEGRAM_TOKEN", "TELEGRAM_BOT_TOKEN", "TG_TOKEN")
TG_CHAT = env("TELEGRAM_CHAT_ID", "CHAT_ID", "TG_CHAT_ID")
DEMO = env("BYBIT_DEMO", default="true").lower() != "false"

# ---- Ayarlar (geri testle ayni) ----
RISK_USDT = 27.0          # stop olursa kayip (komisyon dahil)
TARGET_R = 2.0
FEE_PCT, SLIP_PCT = 0.06, 0.03
MAX_OPEN = 3
LEVERAGE = 5              # sadece teminat icin; risk RISK_USDT ile sinirli
TOP_N = 30
MIN_TURNOVER = 20_000_000
MAX_SIGNAL_AGE_MIN = 15   # yeni islem yalniz mum kapanali bu kadar dakika olduysa (geri testte giris = kapanistan hemen sonra)
REPORT_HOUR_TR = 23
STATE_FILE = os.path.join(HERE, "trend_state.json")
TR = timezone(timedelta(hours=3))
H4_MS, D_MS = 4 * 3600_000, 86400_000

# Kripto olmayan kontratlar (emtia, hisse, ETF) ve sabit coinler taranmaz: strateji bunlarda test edilmedi
EXCLUDE = {"XAUUSDT", "XAUTUSDT", "PAXGUSDT", "XAGUSDT", "NVDAUSDT", "TSLAUSDT", "AAPLUSDT",
           "MSTRUSDT", "COINUSDT", "HOODUSDT", "AMZNUSDT", "GOOGLUSDT", "METAUSDT", "MSFTUSDT",
           "SOXLUSDT", "TQQQUSDT", "SPYUSDT", "QQQUSDT", "CRCLUSDT", "AMDUSDT", "INTCUSDT",
           "PLTRUSDT", "NFLXUSDT", "AVGOUSDT", "TSMUSDT", "BABAUSDT", "ORCLUSDT", "GMEUSDT",
           "USDCUSDT", "USDEUSDT", "FDUSDUSDT"}
AGREEMENT_ERRORS = ("110123", "110126")
BLOCKED = set()

s = HTTP(demo=DEMO, api_key=API_KEY, api_secret=API_SECRET, recv_window=10000)


def log(msg):
    print(datetime.now(TR).strftime("%Y-%m-%d %H:%M:%S"), msg, flush=True)


def tg(msg):
    if not (TG_TOKEN and TG_CHAT):
        return
    try:
        requests.post(f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage",
                      data={"chat_id": TG_CHAT, "text": msg}, timeout=10)
    except Exception as e:
        log(f"Telegram hatasi: {e}")


def load_state():
    try:
        with open(STATE_FILE) as f:
            return json.load(f)
    except Exception:
        return {"open": {}, "last_report": "", "total_pnl": 0.0, "total_trades": 0, "total_wins": 0}


def save_state(st):
    tmp = STATE_FILE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(st, f, indent=1)
    os.replace(tmp, STATE_FILE)


_instruments = {}


def instrument(symbol):
    if symbol not in _instruments:
        r = s.get_instruments_info(category="linear", symbol=symbol)["result"]["list"][0]
        lot, pf = r["lotSizeFilter"], r["priceFilter"]
        _instruments[symbol] = {
            "qty_step": float(lot["qtyStep"]), "min_qty": float(lot["minOrderQty"]),
            "max_qty": float(lot.get("maxMktOrderQty") or lot["maxOrderQty"]),
            "tick": float(pf["tickSize"]), "max_lev": float(r["leverageFilter"]["maxLeverage"]),
        }
    return _instruments[symbol]


def top_symbols():
    t = s.get_tickers(category="linear")["result"]["list"]
    t = [x for x in t if x["symbol"].endswith("USDT") and float(x.get("turnover24h", 0)) >= MIN_TURNOVER
         and x["symbol"] not in EXCLUDE and x["symbol"] not in BLOCKED]
    t.sort(key=lambda x: float(x["turnover24h"]), reverse=True)
    return {x["symbol"]: x for x in t[:TOP_N]}


def klines(symbol, interval, limit, step_ms):
    rows = s.get_kline(category="linear", symbol=symbol, interval=interval, limit=limit)["result"]["list"]
    rows = sorted(rows, key=lambda r: int(r[0]))
    now = time.time() * 1000
    rows = [r for r in rows if int(r[0]) + step_ms <= now]          # yalniz kapanmis mumlar
    return dict(o=[float(r[1]) for r in rows], h=[float(r[2]) for r in rows], l=[float(r[3]) for r in rows],
                c=[float(r[4]) for r in rows], v=[float(r[5]) for r in rows],
                closeT=[int(r[0]) + step_ms - 1 for r in rows])


def analyze(symbol):
    """Son kapanan 4s mumu icin: puan, onceki puan, sinyal yonu, filtre sonucu, plan."""
    k = klines(symbol, "240", 1000, H4_MS)
    d = klines(symbol, "D", 500, D_MS)
    if len(k["c"]) < 260 or len(d["c"]) < 60:
        return None
    I = T.Ind(k)
    htf = T.htf_series(k["closeT"], d)
    i = len(k["c"]) - 1
    sc = T.score_at(I, i, htf[i] if T.ok(htf[i]) else T.N)
    sp = T.score_at(I, i - 1, htf[i - 1] if T.ok(htf[i - 1]) else T.N)
    if sc is None or sp is None:
        return None
    th = T.TH_NORMAL
    side = 1 if (sc >= th and sp < th) else -1 if (sc <= -th and sp > -th) else 0
    age_min = (time.time() * 1000 - k["closeT"][i]) / 60_000
    res = dict(score=sc, prev=sp, side=side, htf=htf[i], ok=False, reasons=[], plan=None, age_min=age_min)
    if side:
        okk, reasons, plan = T.gate(I, i, side, htf[i], FEE_PCT, SLIP_PCT)
        res.update(ok=okk, reasons=reasons, plan=plan)
    return res


def floor_step(x, step):
    return math.floor(x / step + 1e-9) * step


def fmt(x, step):
    dec = max(0, -int(math.floor(math.log10(step)))) if step < 1 else 0
    return f"{x:.{dec}f}"


def open_positions():
    rows = s.get_positions(category="linear", settleCoin="USDT")["result"]["list"]
    return {p["symbol"]: p for p in rows if float(p.get("size", 0)) > 0}


def set_leverage(symbol):
    lev = min(LEVERAGE, instrument(symbol)["max_lev"])
    try:
        s.set_leverage(category="linear", symbol=symbol, buyLeverage=str(lev), sellLeverage=str(lev))
    except Exception as e:
        if "110043" not in str(e):
            log(f"{symbol} kaldirac hatasi: {e}")


def place(symbol, a, st):
    inf = instrument(symbol)
    d = a["side"]
    side = "Buy" if d > 0 else "Sell"
    price = float(s.get_tickers(category="linear", symbol=symbol)["result"]["list"][0]["lastPrice"])
    dist = a["plan"]["dist"]
    cost_unit = 2 * (FEE_PCT + SLIP_PCT) / 100 * price
    qty = floor_step(RISK_USDT / (dist + cost_unit), inf["qty_step"])
    if qty < inf["min_qty"] or qty > inf["max_qty"]:
        log(f"{symbol}: miktar sinir disi ({qty}), atlandi")
        return
    sl, tp = price - d * dist, price + d * TARGET_R * dist
    set_leverage(symbol)
    r = s.place_order(category="linear", symbol=symbol, side=side, orderType="Market",
                      qty=fmt(qty, inf["qty_step"]), takeProfit=fmt(tp, inf["tick"]), stopLoss=fmt(sl, inf["tick"]),
                      tpTriggerBy="LastPrice", slTriggerBy="LastPrice", tpslMode="Full")
    if r.get("retCode") != 0:
        log(f"{symbol} emir hatasi: {r}")
        return
    st["open"][symbol] = {"side": d, "time": time.time(), "entry": price, "sl": sl, "tp": tp, "qty": qty}
    save_state(st)
    msg = (f"ISLEM ACILDI ({'demo' if DEMO else 'GERCEK'})\n{symbol} {'LONG' if d > 0 else 'SHORT'} | puan {a['score']:+d}\n"
           f"Giris ~{price:g} | SL {sl:g} | TP {tp:g}\nRisk ~{RISK_USDT:.0f} USDT")
    log(msg.replace("\n", " | "))
    tg(msg)


def close_position(symbol, p):
    side = "Sell" if p["side"] == "Buy" else "Buy"
    s.place_order(category="linear", symbol=symbol, side=side, orderType="Market", qty=p["size"], reduceOnly=True)


def closed_pnl_since(symbol, since_ms):
    rows = s.get_closed_pnl(category="linear", symbol=symbol, startTime=int(since_ms), limit=50)["result"]["list"]
    return sum(float(x["closedPnl"]) for x in rows)


def record_closed(st, positions):
    for sym in list(st["open"]):
        if sym not in positions:
            info = st["open"].pop(sym)
            try:
                pnl = closed_pnl_since(sym, info["time"] * 1000 - 60_000)
            except Exception:
                pnl = 0.0
            st["total_pnl"] += pnl
            st["total_trades"] += 1
            st["total_wins"] += 1 if pnl > 0 else 0
            msg = f"ISLEM KAPANDI\n{sym}: {pnl:+.2f} USDT\nToplam: {st['total_pnl']:+.2f} USDT | {st['total_trades']} islem"
            log(msg.replace("\n", " | "))
            tg(msg)
    save_state(st)


def daily_report(st):
    now = datetime.now(TR)
    key = now.strftime("%Y-%m-%d")
    if now.hour != REPORT_HOUR_TR or now.minute < 55 or st.get("last_report") == key:
        return
    start = now.replace(hour=0, minute=0, second=0, microsecond=0).timestamp() * 1000
    rows, cursor = [], None
    try:
        while True:
            kw = dict(category="linear", startTime=int(start), limit=100)
            if cursor:
                kw["cursor"] = cursor
            res = s.get_closed_pnl(**kw)["result"]
            rows += res["list"]
            cursor = res.get("nextPageCursor")
            if not cursor or not res["list"]:
                break
    except Exception as e:
        log(f"Rapor hatasi: {e}")
    pnl = sum(float(x["closedPnl"]) for x in rows)
    wins = sum(1 for x in rows if float(x["closedPnl"]) > 0)
    tg(f"GUNLUK RAPOR - trend botu ({'demo' if DEMO else 'GERCEK'})\n"
       f"Bugun: {pnl:+.2f} USDT | {len(rows)} islem, {wins} karli\n"
       f"Bot toplami: {st['total_pnl']:+.2f} USDT | {st['total_trades']} islem, {st['total_wins']} karli")
    st["last_report"] = key
    save_state(st)


def scan(st):
    positions = open_positions()
    record_closed(st, positions)
    # botun kendi pozisyonlari: ters sinyalde kapat
    for sym in list(st["open"]):
        if sym not in positions:
            continue
        try:
            a = analyze(sym)
        except Exception as e:
            log(f"{sym} veri hatasi: {e}")
            continue
        side = st["open"][sym]["side"]
        if a and T.sign(a["score"]) == -side and abs(a["score"]) >= T.TH_NORMAL:
            log(f"{sym}: ters sinyal (puan {a['score']:+d}), pozisyon kapatiliyor")
            try:
                close_position(sym, positions[sym])
            except Exception as e:
                log(f"{sym} kapatma hatasi: {e}")
    time.sleep(2)
    positions = open_positions()
    record_closed(st, positions)
    if len(positions) >= MAX_OPEN:
        log(f"Acik pozisyon {len(positions)}/{MAX_OPEN}, yeni islem yok")
        return
    tickers = top_symbols()
    found = blocked = 0
    for sym in tickers:
        if sym in positions:
            continue
        try:
            a = analyze(sym)
        except Exception as e:
            log(f"{sym} veri hatasi: {e}")
            continue
        time.sleep(0.25)
        if not a or not a["side"]:
            continue
        if a["age_min"] > MAX_SIGNAL_AGE_MIN:
            log(f"{sym}: sinyal {a['age_min']:.0f} dk once kapanan mumda, gec giris yapilmaz")
            continue
        if not a["ok"]:
            blocked += 1
            log(f"{sym}: {'LONG' if a['side'] > 0 else 'SHORT'} sinyali filtreye takildi ({'; '.join(a['reasons'])})")
            continue
        found += 1
        try:
            place(sym, a, st)
        except Exception as e:
            if any(code in str(e) for code in AGREEMENT_ERRORS):
                BLOCKED.add(sym)
                log(f"{sym}: sozlesme onayi gerekiyor, bu calismada atlanacak")
            else:
                log(f"{sym} emir hatasi: {e}")
        positions = open_positions()
        if len(positions) >= MAX_OPEN:
            break
    log(f"Tarama bitti: {len(tickers)} coin, {found} islem sinyali, {blocked} filtrelendi, acik {len(positions)}")


def wait_next_bar():
    nxt = (math.floor(time.time() / 14400) + 1) * 14400 + 10       # her 4 saatlik mum kapanisi + 10 sn
    while time.time() < nxt:
        time.sleep(min(30, max(0.5, nxt - time.time())))
        try:
            daily_report(load_state())
        except Exception:
            pass


def check():
    print("Mod:", "DEMO" if DEMO else "GERCEK PARA")
    print("API anahtari:", "var" if API_KEY else "YOK", "| Telegram:", "var" if TG_TOKEN and TG_CHAT else "yok")
    w = s.get_wallet_balance(accountType="UNIFIED", coin="USDT")["result"]["list"][0]
    print("Bakiye (USDT esdegeri):", w.get("totalEquity"))
    syms = top_symbols()
    print("Taranacak coin:", len(syms), ", ".join(list(syms)[:10]), "...")
    for sym in list(syms)[:5]:
        a = analyze(sym)
        print(f"  {sym}: puan {a['score']:+d} (onceki {a['prev']:+d}), 1g trend {a['htf']:+.2f}" if a else f"  {sym}: veri yetersiz")
    tg(f"Trend botu kontrol OK ({'demo' if DEMO else 'GERCEK'})")
    print("Kontrol tamam.")


def main():
    if "--check" in sys.argv:
        check()
        return
    log(f"Trend botu basladi - {'DEMO' if DEMO else 'GERCEK PARA'}")
    tg(f"Trend botu basladi ({'demo' if DEMO else 'GERCEK'})")
    while True:
        st = load_state()
        try:
            scan(st)
        except Exception as e:
            log(f"Tarama hatasi: {e}\n{traceback.format_exc()}")
        wait_next_bar()


if __name__ == "__main__":
    main()
