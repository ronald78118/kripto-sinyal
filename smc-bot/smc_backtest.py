"""smc_strategy.py kurallarinin geri testi. Kullanim: python3 smc_backtest.py [veri_klasoru]"""
import json, os, sys
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import smc_strategy as S

DATA = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('{') else 'd'
MAKER, TAKER, SLIP, RISK = 0.0002, 0.00055, 0.0003, 27.0
SYMS = ('BTCUSDT,ETHUSDT,SOLUSDT,BNBUSDT,XRPUSDT,DOGEUSDT,ADAUSDT,AVAXUSDT,LINKUSDT,SUIUSDT,TRXUSDT,DOTUSDT,'
        'ZECUSDT,HYPEUSDT,LTCUSDT,NEARUSDT,AAVEUSDT,PEPEUSDT,ENAUSDT,WIFUSDT,ARBUSDT,OPUSDT,APTUSDT').split(',')


def load(sym, tf):
    f = f'{DATA}/{sym}_{tf}.json'
    if not os.path.exists(f):
        return None
    r = json.load(open(f))
    df = pd.DataFrame([x[:6] for x in r], columns=['ts', 'open', 'high', 'low', 'close', 'volume']).astype(float)
    return df.drop_duplicates('ts').sort_values('ts').reset_index(drop=True)


def prep(sym, cfg):
    m, h4 = load(sym, '30m'), load(sym, '4h')
    if m is None or h4 is None or len(m) < 500 or len(h4) < 260:
        return None
    h4 = h4.assign(trend=S.htf_trend(h4), ct=h4['ts'] + 4 * 3600_000)
    m['ct'] = m['ts'] + 1800_000
    m = pd.merge_asof(m, h4[['ct', 'trend']], on='ct', direction='backward')
    m['trend'] = m['trend'].fillna(0).astype(int)
    return m, S.Prepared(m, cfg)


def run(m, P):
    o, h, l, c, ts, tr = P.o, P.h, P.l, P.c, m['ct'].to_numpy(), m['trend'].to_numpy()
    n, trades, pend, pos, used = len(m), [], None, None, set()
    for t in range(250, n):
        if pos:                                   # acik pozisyon
            d = pos['side']
            if (d > 0 and l[t] <= pos['stop']) or (d < 0 and h[t] >= pos['stop']):
                ex = (min(pos['stop'], o[t]) if d > 0 else max(pos['stop'], o[t])) * (1 - d * SLIP)
                fee = TAKER
                why = 'stop'
            elif not pos['fill_bar'] == t and ((d > 0 and h[t] >= pos['tp']) or (d < 0 and l[t] <= pos['tp'])):
                ex, fee, why = pos['tp'], TAKER, 'hedef'   # Bybit TP piyasa emriyle kapanir
            else:
                ex = None
            if ex is not None:
                q = pos['q']
                pnl = q * d * (ex - pos['entry']) - q * (pos['entry'] * MAKER + ex * fee)
                trades.append(dict(t=ts[t], side=d, pnl=pnl, R=pnl / RISK, why=why, fvg=pos['fvg'], ob=pos['ob']))
                pos = None
            continue
        if pend:                                  # bekleyen limit emir
            d, e = pend['side'], pend['entry']
            if t > pend['expire'] or (d > 0 and (h[t] > pend['H'] and l[t] > e)) or (d < 0 and (l[t] < pend['H'] and h[t] < e)):
                pend = None
            elif (d > 0 and l[t] <= e) or (d < 0 and h[t] >= e):
                fill = min(e, o[t]) if d > 0 else max(e, o[t])
                dist = d * (fill - pend['stop'])
                q = RISK / (dist + fill * (MAKER + TAKER + SLIP))
                pos = dict(pend, entry=fill, q=q, fill_bar=t)
                pend = None
                d = pos['side']                   # dolum mumunda stop kontrolu (kotumser)
                if (d > 0 and l[t] <= pos['stop']) or (d < 0 and h[t] >= pos['stop']):
                    ex = pos['stop'] * (1 - d * SLIP)
                    pnl = q * d * (ex - pos['entry']) - q * (pos['entry'] * MAKER + ex * TAKER)
                    trades.append(dict(t=ts[t], side=d, pnl=pnl, R=pnl / RISK, why='stop', fvg=pos['fvg'], ob=pos['ob']))
                    pos = None
                continue
            else:
                continue
        su = S.find_setup(P, t, tr[t])
        if su and su['leg_id'] not in used:
            used.add(su['leg_id'])
            pend = su
    return trades


def evaluate(over=None, label='', verbose=False):
    cfg = dict(S.CFG, **(over or {}))
    allt, per = [], []
    for s in SYMS:
        r = prep(s, cfg)
        if r is None:
            continue
        t = run(*r)
        allt += [dict(x, s=s) for x in t]
        per.append((s, len(t), sum(x['pnl'] for x in t)))
    df = pd.DataFrame(allt)
    if df.empty:
        print(label, 'islem yok')
        return df
    cut = df.t.quantile(0.5)
    days = (df.t.max() - df.t.min()) / 86400_000
    pos = sum(1 for _, n, p in per if p > 0)
    print(f"{label:30s} n={len(df):4d} ({len(df)/days:.1f}/gun) kazanc%={100*(df.pnl>0).mean():4.1f} "
          f"ortR={df.R.mean():+.3f} toplam={df.pnl.sum():+7.0f} USDT | ilk yari {df[df.t<cut].R.mean():+.3f} "
          f"son yari {df[df.t>=cut].R.mean():+.3f} | karli coin {pos}/{len(per)}")
    if verbose:
        print('  long/short:', df.groupby('side').R.agg(['count', 'mean']).round(3).to_dict())
        print('  ', ' '.join(f"{s.replace('USDT','')}:{n}/{p:+.0f}" for s, n, p in per))
        eq = df.sort_values('t').pnl.cumsum()
        print(f"  {days:.0f} gun, en buyuk dusus {(eq.cummax()-eq).max():.0f} USDT")
    return df


if __name__ == '__main__':
    over = json.loads(sys.argv[-1]) if sys.argv[-1].startswith('{') else {}
    evaluate(over, 'SMC 30dk ' + json.dumps(over), verbose=True)
