"""Twenty-second research batch, 1 January 2027: holding overnight and for a few days (allowed by Mark today for
research). Declared in research/log.md before running. Develop and validate only: no lock-box data is downloaded.

Daily opens (09:30) and closes (16:00) from January 2016, prices adjusted for dividends and splits. "At the close"
means the 16:00 print; a real order would go a few minutes earlier. 1 bp a round trip. One row per trade, dated
by its entry day.

N. The night premium. Reason: those who will not carry risk overnight sell into the close and buy back after the
   open, and pay the holder for it. Buy at every close, sell at the next open.   (1) SPY  (2) QQQ
T. Turn of the month, held through. Reason: pension and salary money is invested around the month end. The
   intraday version failed on 31 December; the published effect is close to close. Buy SPY at the close of the
   second-to-last session of the month, sell at the close of the third session of the next.   (3) SPY
R. Three falls and a bounce. Reason: after forced or frightened selling, whoever buys is paid for providing
   liquidity. After three lower closes in a row, buy at that close; sell at the first higher close, or at the
   fifth session's close if none comes.   (4) SPY  (5) QQQ

    python -u batch22.py --out results
"""
import argparse
import json
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from batch12 import report
from batch19 import LAST, fetch

SYMBOLS = ("SPY", "QQQ")
IBS = (("QQQ", 0.10), ("DIA", 0.20), ("SPY", 0.20))     # levels as published, one per fund


def daily(t):
    d = pd.DataFrame(dict(open=t["open"][0], close=t["close"][LAST]))
    if "high" in t:
        d["high"] = t["high"].max(axis=1)
    if "low" in t:
        d["low"] = t["low"].min(axis=1)
    return d


def ibs_bounce(d, below, above=0.5):
    """Internal bar strength, as in the reel Mark sent: where the close sits in the day's range, 0 at the low and
    1 at the high. Buy the close when it is below `below`; sell at the first later close where it is above `above`.
    No stop, no target. (The reel reads it at 15:55; the close stands in for that here.)"""
    rng = (d["high"] - d["low"]).values
    c, lo, days = d["close"].values, d["low"].values, list(d.index)
    ibs = np.where(rng > 0, (c - lo) / np.where(rng > 0, rng, 1), 0.5)
    rows, i = [], 1
    while i < len(c) - 1:
        if ibs[i] < below:
            j = i + 1
            while j < len(c) - 1 and not ibs[j] > above:
                j += 1
            rows.append((days[i], c[j] / c[i] - 1, 1, j - i))
            i = j + 1
        else:
            i += 1
    return pd.DataFrame(rows, columns=["date", "ret", "trades", "held"])


def rsi(close, n=2):
    """Wilder's RSI, the standard form."""
    ch = close.diff()
    up = ch.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    down = (-ch.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    out = 100 - 100 / (1 + up / down.replace(0, np.nan))
    return out.where(~((down == 0) & (up > 0)), 100.0)      # nothing but rises: 100 by definition


def rsi_bounce(d, below=15, n=2):
    """As published by QuantifiedStrategies (sent by Mark): when RSI(2) closes below 15, buy that close; sell at
    the first close above the previous day's high. No stop and no time limit in the published rule."""
    r, c, h, days = rsi(d["close"], n).values, d["close"].values, d["high"].values, list(d.index)
    rows, i = [], 10
    while i < len(c) - 1:
        if np.isfinite(r[i]) and r[i] < below:
            j = i + 1
            while j < len(c) - 1 and c[j] <= h[j - 1]:
                j += 1
            rows.append((days[i], c[j] / c[i] - 1, 1, j - i))
            i = j + 1
        else:
            i += 1
    return pd.DataFrame(rows, columns=["date", "ret", "trades", "held"])


def night(d):
    r = d["open"].shift(-1) / d["close"] - 1
    r = r.dropna()
    return pd.DataFrame(dict(date=list(r.index), ret=r.values, trades=1))


def turn_of_month(d):
    days = list(d.index)
    ym = [(x.year, x.month) for x in days]
    rows = []
    for i in range(1, len(days) - 1):
        if ym[i + 1] != ym[i] and ym[i - 1] == ym[i]:          # i is the last session of its month
            a, b = i - 1, i + 3                                 # second-to-last session in, third new session out
            if b < len(days) and ym[b] == ym[i + 1]:
                rows.append((days[a], d["close"].iloc[b] / d["close"].iloc[a] - 1, 1))
    return pd.DataFrame(rows, columns=["date", "ret", "trades"])


def three_falls(d, falls=3, longest=5):
    c = d["close"].values
    days = list(d.index)
    rows, i = [], falls
    while i < len(c) - 1:
        if all(c[i - k] < c[i - k - 1] for k in range(falls)):
            j = i + 1
            while j < len(c) - 1 and j - i < longest and c[j] <= c[j - 1]:
                j += 1
            rows.append((days[i], c[j] / c[i] - 1, 1, j - i))
            i = j + 1 if c[j] > c[j - 1] else j                # never two positions at once
        else:
            i += 1
    return pd.DataFrame(rows, columns=["date", "ret", "trades", "held"])


def vix_history():
    """Daily VIX closes from Cboe's own published file: {date: close}."""
    import csv
    import io
    import urllib.request
    req = urllib.request.Request("https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv",
                                 headers={"User-Agent": "Mozilla/5.0 (research; day-trade-bot)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        rows = list(csv.DictReader(io.StringIO(r.read().decode())))
    return {datetime.strptime(x["DATE"], "%m/%d/%Y").date(): float(x["CLOSE"]) for x in rows}


def vix_spike(d, vix, look=20, n=5, above=70):
    """As published by QuantifiedStrategies (sent by Mark): the fear gauge closes at a new 20-day high with its
    5-day RSI above 70. The index's close is set 15 minutes after shares close, so the buy is at the NEXT open, not
    that close. Sell at the first close above the previous day's high. `vix` is a Series of closes by date."""
    v = vix.reindex(d.index).ffill()
    sig = (v >= v.rolling(look).max()) & (rsi(v, n) > above)
    o, c, h, days, s = d["open"].values, d["close"].values, d["high"].values, list(d.index), sig.values
    rows, i = [], look
    while i < len(c) - 2:
        if s[i]:
            j = i + 1
            while j < len(c) - 1 and c[j] <= h[j - 1]:
                j += 1
            rows.append((days[i + 1], c[j] / o[i + 1] - 1, 1, j - i))
            i = j + 1
        else:
            i += 1
    return pd.DataFrame(rows, columns=["date", "ret", "trades", "held"])


def drift_check(d, trades, dev_end):
    """Not a test: how much of the bounce is just the market's usual rise over the same number of sessions.
    Each trade's result less (sessions held x the average close-to-close move of all days in its period)."""
    cc = d["close"].pct_change().dropna()
    out = {}
    for name, keep in (("develop", lambda x: x < dev_end), ("validate", lambda x: x >= dev_end)):
        base = float(cc[[keep(x) for x in cc.index]].mean())
        t = trades[[keep(x) for x in trades.date]]
        extra = t.ret - 0.0001 - t.held * base
        out[name] = dict(usual_bps_a_session=round(base * 1e4, 2), average_sessions_held=round(float(t.held.mean()), 2),
                         above_usual_bps=round(float(extra.mean() * 1e4), 1),
                         t=round(float(extra.mean() / extra.std(ddof=1) * np.sqrt(len(extra))), 2), trades=int(len(t)))
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="results")
    a = p.parse_args()
    t = fetch(SYMBOLS + ("DIA",))
    if any(s not in t for s in SYMBOLS + ("DIA",)):
        raise SystemExit("bars missing")
    d = {s: daily(t[s]) for s in SYMBOLS + ("DIA",)}
    days = list(d["SPY"].index)
    assert max(days) < datetime(2025, 12, 29).date(), "lock-box data must not be loaded"
    dev_end = days[int(len(days) * 0.75)]
    tests = [("N1 night premium: SPY", night(d["SPY"])), ("N2 night premium: QQQ", night(d["QQQ"])),
             ("T3 turn of the month, held through: SPY", turn_of_month(d["SPY"])),
             ("R4 three falls and a bounce: SPY", three_falls(d["SPY"])), ("R5 three falls and a bounce: QQQ", three_falls(d["QQQ"])),
             ("Q6 RSI(2) below 15, out above yesterday's high: SPY", rsi_bounce(d["SPY"])),
             ("Q7 RSI(2) below 15, out above yesterday's high: QQQ", rsi_bounce(d["QQQ"]))]
    ibs_trades = {s: ibs_bounce(d[s], lvl) for s, lvl in IBS}
    tests += [(f"I internal bar strength below {lvl:.2f}: {s}", ibs_trades[s]) for s, lvl in IBS]
    fear = {}
    try:
        vx = pd.Series(vix_history()).sort_index()
        vx = vx[[x < datetime(2025, 12, 29).date() for x in vx.index]]
        fear["VIX index (Cboe)"] = vx
    except Exception as e:
        print(f"Cboe VIX file not reached: {type(e).__name__} {str(e)[:100]}", flush=True)
    try:
        fear["VIXY stand-in"] = daily(fetch(("VIXY",))["VIXY"])["close"]
    except Exception as e:
        print(f"VIXY not reached: {type(e).__name__}", flush=True)
    vix_trades = {k: vix_spike(d["SPY"], v) for k, v in fear.items()}
    tests += [(f"V8 fear spike, buy SPY next open ({k})", v) for k, v in vix_trades.items()]
    out = []
    for name, df in tests:
        r = report(name, df, 0.0001, dev_end)
        r["worst_trade_pct"] = round(float(df["ret"].min() * 100), 2) if len(df) else 0.0
        out.append(r)
    meta = dict(first=str(days[0]), last=str(days[-1]), days=len(days), develop_to=str(dev_end),
                drift_check={s: drift_check(d[s], three_falls(d[s]), dev_end) for s in SYMBOLS},
                drift_check_rsi={s: drift_check(d[s], rsi_bounce(d[s]), dev_end) for s in SYMBOLS},
                rsi_longest_hold={s: int(rsi_bounce(d[s]).held.max()) for s in SYMBOLS},
                ibs_drift_check={s: drift_check(d[s], v, dev_end) for s, v in ibs_trades.items()},
                ibs_longest_hold={s: int(v.held.max()) for s, v in ibs_trades.items()},
                ibs_days_also_rsi={s: round(len(set(ibs_trades[s].date) & set(rsi_bounce(d[s]).date)) / max(1, len(rsi_bounce(d[s]))), 2) for s in SYMBOLS},
                fear_sources={k: [str(v.index[0]), str(v.index[-1]), int(len(v))] for k, v in fear.items()},
                fear_drift_check={k: drift_check(d["SPY"], v, dev_end) for k, v in vix_trades.items() if len(v) > 10},
                fear_days_also_rsi={k: round(len({x for x in v.date} & {days[days.index(x) + 1] for x in rsi_bounce(d["SPY"]).date if days.index(x) + 1 < len(days)}) / max(1, len(v)), 2) for k, v in vix_trades.items()},
                same_days={s: round(len(set(three_falls(d[s]).date) & set(rsi_bounce(d[s]).date)) / max(1, len(three_falls(d[s]))), 2) for s in SYMBOLS})
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "batch22.json").write_text(json.dumps(dict(meta=meta, results=out), indent=1, default=float))
    print(json.dumps(meta))
    for r in out:
        print(r["strategy"], "| gross", r["gross_bps"], "| dev", {k: float(v) for k, v in r["dev"].items()},
              "| val", {k: float(v) for k, v in r["val"].items()}, "| worst", r["worst_trade_pct"], "|", r["by_year"])


if __name__ == "__main__":
    main()
