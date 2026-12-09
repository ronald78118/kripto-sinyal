#!/usr/bin/env python3
"""
SMC botu - 30 dakika, FVG + Order Block + Fibonacci golden zone, Bybit DEMO.
Kurallar smc_strategy.py dosyasindadir; geri test (smc_backtest.py) ayni dosyayi kullanir.

.env (ayni klasorde): BYBIT_API_KEY / API_KEY, BYBIT_API_SECRET / API_SECRET,
  TELEGRAM_TOKEN / TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID / CHAT_ID,
  BYBIT_DEMO=true  (false yazilmadikca DEMO calisir)

Kontrol:  python3 smc_bot.py --check
Calistir: python3 smc_bot.py
"""
import json, math, os, sys, time, traceback
from datetime import datetime, timedelta, timezone

import pandas as pd
import requests
from dotenv import load_dotenv
from pybit.unified_trading import HTTP

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import smc_strategy as S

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

# ---- Ayarlar ----
RISK_USDT = 27.0                  # stop olursa kayip (komisyon dahil)
MAX_OPEN = 3                      # acik pozisyon + bekleyen emir toplami
LEVERAGE = 5                      # sadece teminat icin; risk RISK_USDT ile sinirli
TOP_N = 30
MIN_TURNOVER = 20_000_000
COST_PCT = 0.0002 + 0.00055 + 0.0003   # maker giris + taker cikis + kayma
REPORT_HOUR_TR = 23
STATE_FILE = os.path.join(HERE, "smc_state.json")
TR = timezone(timedelta(hours=3))
BAR_MS = 30 * 60_000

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
        return {"open": {}, "pending": {}, "used_legs": {}, "last_report": "",
                "total_pnl": 0.0, "total_trades": 0, "total_wins": 0}


def save_state(st):
    tmp = STATE_FILE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(st, f, indent=1)
    os.replace(tmp, STATE_FILE)


# ---------------- Veri ----------------
_instruments = {}


def instrument(symbol):
    if symbol not in _instruments:
        r = s.get_instruments_info(category="linear", symbol=symbol)["result"]["list"][0]
        lot, pf = r["lotSizeFilter"], r["priceFilter"]
        _instruments[symbol] = {
            "qty_step": float(lot["qtyStep"]), "min_qty": float(lot["minOrderQty"]),
            "max_qty": float(lot["maxOrderQty"]), "tick": float(pf["tickSize"]),
            "max_lev": float(r["leverageFilter"]["maxLeverage"]),
        }
    return _instruments[symbol]


def top_symbols():
    t = s.get_tickers(category="linear")["result"]["list"]
    t = [x for x in t if x["symbol"].endswith("USDT") and float(x.get("turnover24h", 0)) >= MIN_TURNOVER
         and x["symbol"] not in EXCLUDE and x["symbol"] not in BLOCKED]
    t.sort(key=lambda x: float(x["turnover24h"]), reverse=True)
    return {x["symbol"]: x for x in t[:TOP_N]}


def klines(symbol, interval, limit):
    rows = s.get_kline(category="linear", symbol=symbol, interval=interval, limit=limit)["result"]["list"]
    df = pd.DataFrame(rows, columns=["ts", "open", "high", "low", "close", "volume", "turnover"]).astype(float)
    df = df.sort_values("ts").reset_index(drop=True)
    step = int(interval) * 60_000
    if df["ts"].iloc[-1] + step > time.time() * 1000:   # kapanmamis son mum
        df = df.iloc[:-1]
    return df.reset_index(drop=True)


def check_setup(symbol):
    m = klines(symbol, "30", 400)
    h4 = klines(symbol, "240", 300)
    if len(m) < 300 or len(h4) < 260:
        return None, None
    trend = int(S.htf_trend(h4).iloc[-1])
    P = S.Prepared(m)
    su = S.find_setup(P, len(m) - 1, trend)
    if su:
        su["leg_ts"] = int(m["ts"].iloc[su["leg_id"]])
        su["expire_ts"] = int(m["ts"].iloc[su["leg_id"]] + (S.CFG["PIVOT_W"] + S.CFG["EXPIRE_BARS"] + 1) * BAR_MS)
    return su, m


# ---------------- Emirler ----------------
def floor_step(x, step):
    return math.floor(x / step + 1e-9) * step


def round_tick(x, tick):
    return round(round(x / tick) * tick, 12)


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


def place_limit(symbol, su, st):
    inf = instrument(symbol)
    d = su["side"]
    side = "Buy" if d > 0 else "Sell"
    entry = round_tick(su["entry"], inf["tick"])
    sl = round_tick(su["stop"], inf["tick"])
    tp = round_tick(su["tp"], inf["tick"])
    dist = d * (entry - sl)
    qty = floor_step(RISK_USDT / (dist + entry * COST_PCT), inf["qty_step"])
    if qty < inf["min_qty"] or qty > inf["max_qty"]:
        log(f"{symbol}: miktar sinir disi ({qty}), atlandi")
        return
    last = float(s.get_tickers(category="linear", symbol=symbol)["result"]["list"][0]["lastPrice"])
    if d * (last - entry) <= 0:                     # fiyat giris seviyesini coktan gecmis
        log(f"{symbol}: fiyat giris seviyesini gecmis, atlandi")
        return
    set_leverage(symbol)
    r = s.place_order(category="linear", symbol=symbol, side=side, orderType="Limit",
                      qty=fmt(qty, inf["qty_step"]), price=fmt(entry, inf["tick"]), timeInForce="PostOnly",
                      takeProfit=fmt(tp, inf["tick"]), stopLoss=fmt(sl, inf["tick"]),
                      tpTriggerBy="LastPrice", slTriggerBy="LastPrice", tpslMode="Full")
    if r.get("retCode") != 0:
        log(f"{symbol} emir hatasi: {r}")
        return
    st["pending"][symbol] = {"order_id": r["result"]["orderId"], "side": d, "entry": entry, "sl": sl, "tp": tp,
                             "qty": qty, "H": su["H"], "L": su["L"], "expire_ts": su["expire_ts"],
                             "time": time.time()}
    st["used_legs"][symbol] = su["leg_ts"]
    save_state(st)
    yon = "LONG" if d > 0 else "SHORT"
    poi = "+".join(x for x, ok in (("FVG", su["fvg"]), ("OB", su["ob"])) if ok)
    msg = (f"LIMIT EMIR ({'demo' if DEMO else 'GERCEK'})\n{symbol} {yon} | {poi} + Fib 0.618\n"
           f"Giris {entry:g} | SL {sl:g} | TP {tp:g}\nRisk ~{RISK_USDT:.0f} USDT")
    log(msg.replace("\n", " | "))
    tg(msg)


def order_status(symbol, order_id):
    rows = s.get_open_orders(category="linear", symbol=symbol, orderId=order_id)["result"]["list"]
    if rows:
        return rows[0]["orderStatus"]
    rows = s.get_order_history(category="linear", symbol=symbol, orderId=order_id)["result"]["list"]
    return rows[0]["orderStatus"] if rows else "Unknown"


def cancel(symbol, order_id):
    try:
        s.cancel_order(category="linear", symbol=symbol, orderId=order_id)
    except Exception as e:
        log(f"{symbol} iptal hatasi: {e}")


def closed_pnl_since(symbol, since_ms):
    rows = s.get_closed_pnl(category="linear", symbol=symbol, startTime=int(since_ms), limit=50)["result"]["list"]
    return sum(float(x["closedPnl"]) for x in rows)


def manage(st, positions):
    now_ms = time.time() * 1000
    # bekleyen emirler: doldu mu, iptal mi?
    for sym in list(st["pending"]):
        p = st["pending"][sym]
        try:
            status = order_status(sym, p["order_id"])
        except Exception as e:
            log(f"{sym} emir durumu okunamadi: {e}")
            continue
        if status == "Filled" or sym in positions:
            st["open"][sym] = dict(p, time=time.time())
            st["pending"].pop(sym)
            msg = f"EMIR DOLDU\n{sym} {'LONG' if p['side'] > 0 else 'SHORT'} giris {p['entry']:g}"
            log(msg.replace("\n", " | "))
            tg(msg)
            continue
        if status in ("Cancelled", "Rejected", "Deactivated", "Unknown"):
            log(f"{sym}: emir {status}, listeden cikarildi")
            st["pending"].pop(sym)
            continue
        reason = None
        if now_ms > p["expire_ts"]:
            reason = "sure doldu"
        else:
            try:
                last_bar = klines(sym, "30", 3).iloc[-1]
                d = p["side"]
                if (d > 0 and last_bar["high"] > p["H"]) or (d < 0 and last_bar["low"] < p["H"]):
                    reason = "fiyat tepeyi/dibi gecti, kurulum bozuldu"
                elif (d > 0 and last_bar["low"] <= p["L"]) or (d < 0 and last_bar["high"] >= p["L"]):
                    reason = "itki baslangici kirildi"
            except Exception:
                pass
        if reason:
            cancel(sym, p["order_id"])
            st["pending"].pop(sym)
            log(f"{sym}: emir iptal ({reason})")
    # kapanan pozisyonlar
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
    tg(f"GUNLUK RAPOR - SMC botu ({'demo' if DEMO else 'GERCEK'})\n"
       f"Bugun: {pnl:+.2f} USDT | {len(rows)} islem, {wins} karli\n"
       f"Bot toplami: {st['total_pnl']:+.2f} USDT | {st['total_trades']} islem, {st['total_wins']} karli")
    st["last_report"] = key
    save_state(st)


def scan(st):
    positions = open_positions()
    manage(st, positions)
    busy = set(positions) | set(st["pending"])
    if len(busy) >= MAX_OPEN:
        log(f"Acik pozisyon + bekleyen emir {len(busy)}/{MAX_OPEN}, yeni emir yok")
        return
    found = 0
    tickers = top_symbols()
    for sym in tickers:
        if sym in busy:
            continue
        try:
            su, _ = check_setup(sym)
        except Exception as e:
            log(f"{sym} veri hatasi: {e}")
            continue
        time.sleep(0.25)
        if not su or st["used_legs"].get(sym) == su["leg_ts"]:
            continue
        found += 1
        try:
            place_limit(sym, su, st)
        except Exception as e:
            if any(code in str(e) for code in AGREEMENT_ERRORS):
                BLOCKED.add(sym)
                log(f"{sym}: sozlesme onayi gerekiyor, bu calismada atlanacak")
            else:
                log(f"{sym} emir hatasi: {e}")
        busy = set(open_positions()) | set(st["pending"])
        if len(busy) >= MAX_OPEN:
            break
    log(f"Tarama bitti: {len(tickers)} coin, {found} kurulum, acik+bekleyen {len(busy)}")


def wait_next_bar():
    nxt = (math.floor(time.time() / 1800) + 1) * 1800 + 5      # her 30 dk + 5 sn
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
    n = 0
    for sym in list(syms)[:10]:
        su, _ = check_setup(sym)
        if su:
            n += 1
            print(" ", sym, "kurulum:", {k: su[k] for k in ("side", "entry", "stop", "tp", "fvg", "ob")})
    print(f"Ilk 10 coinde {n} kurulum. Kontrol tamam.")
    tg(f"SMC botu kontrol OK ({'demo' if DEMO else 'GERCEK'})")


def main():
    if "--check" in sys.argv:
        check()
        return
    log(f"SMC botu basladi - {'DEMO' if DEMO else 'GERCEK PARA'}")
    tg(f"SMC botu basladi ({'demo' if DEMO else 'GERCEK'})")
    while True:
        st = load_state()
        try:
            scan(st)
        except Exception as e:
            log(f"Tarama hatasi: {e}\n{traceback.format_exc()}")
        wait_next_bar()


if __name__ == "__main__":
    main()
