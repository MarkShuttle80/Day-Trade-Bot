"""Twenty-fourth research batch, 2 January 2027: daily rules on the long history.

Free daily prices go back to 1993 (SPY) and 1999 (QQQ), and the VIX to 1990. So a daily rule can be developed on
every year before 2016, validated on January 2016 to 28 December 2025 and, if it clears both, read once on 2026.
Declared in research/log.md before running. Nothing from 29 December 2025 on is kept in memory here.

Costs: 5 bp a round trip before 2016 (spreads were wider, far wider before 2001) and 1 bp from 2016.

  V  the VIX spike rule on SPY, as tested on 1 January (buy the next open, sell above yesterday's high)      (1)
  F  three falls and a bounce, SPY and QQQ, as tested on 1 January                                            (2)
  T  the RSI(2) bounce only while the fund is above its 200-day average, as its authors publish it            (2)
  S  the RSI(2) bounce with a catastrophe stop: out at any close 5% or more below the entry                   (2)
  M  turn of the month held through, SPY, as tested on 1 January                                              (1)
  H  the session before a US market holiday: buy the close two sessions before, sell the close the day before (1)

T and S are versions of Spring and Pogo's rule (rule 18). They are judged against the rule as it stands, shown beside
them, on the average trade and on the deepest fall, not only on their own t.

    python -u batch24.py --out results
"""
import argparse
import json
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from batch12 import stats
from batch22 import rsi, rsi_bounce, three_falls, turn_of_month, vix_history, vix_spike
from decades import fetch

OURS_FROM, LOCKBOX_START = date(2016, 1, 4), date(2025, 12, 29)
OLD_COST, NEW_COST = 0.0005, 0.0001


def rsi_trend(d, below=15, n=2, slow=200):
    """The RSI(2) bounce, entered only on a close above the fund's 200-day average. Exit unchanged."""
    r, c, h, days = rsi(d["close"], n).values, d["close"].values, d["high"].values, list(d.index)
    avg = d["close"].rolling(slow).mean().values
    rows, i = [], slow
    while i < len(c) - 1:
        if np.isfinite(r[i]) and r[i] < below and c[i] > avg[i]:
            j = i + 1
            while j < len(c) - 1 and c[j] <= h[j - 1]:
                j += 1
            rows.append((days[i], c[j] / c[i] - 1, 1, j - i))
            i = j + 1
        else:
            i += 1
    return pd.DataFrame(rows, columns=["date", "ret", "trades", "held"])


def rsi_stop(d, below=15, n=2, stop=0.05):
    """The RSI(2) bounce with one addition: out at the first close `stop` or more below the entry price."""
    r, c, h, days = rsi(d["close"], n).values, d["close"].values, d["high"].values, list(d.index)
    rows, i = [], 10
    while i < len(c) - 1:
        if np.isfinite(r[i]) and r[i] < below:
            j = i + 1
            while j < len(c) - 1 and c[j] <= h[j - 1] and c[j] > c[i] * (1 - stop):
                j += 1
            rows.append((days[i], c[j] / c[i] - 1, 1, j - i))
            i = j + 1
        else:
            i += 1
    return pd.DataFrame(rows, columns=["date", "ret", "trades", "held"])


def pre_holiday(d):
    """A weekday with no session is a market holiday. Hold the last session before it, close to close."""
    days, c = list(d.index), d["close"].values
    have = set(days)
    rows = []
    for i in range(1, len(days) - 1):
        nxt = days[i] + pd.Timedelta(days=1)
        while nxt.weekday() >= 5:
            nxt += pd.Timedelta(days=1)
        nxt = nxt.date() if hasattr(nxt, "date") and not isinstance(nxt, date) else nxt
        if nxt not in have and nxt < days[-1]:                 # the next weekday has no session: tomorrow is a holiday
            rows.append((days[i - 1], c[i] / c[i - 1] - 1, 1, 1))
    return pd.DataFrame(rows, columns=["date", "ret", "trades", "held"])


def deepest_fall(net):
    eq = np.cumsum(np.asarray(net, float))
    return round(float((eq - np.maximum.accumulate(eq)).min() * 100), 1) if len(eq) else 0.0


def judge(name, d, trades):
    """Develop on every year before 2016 at 5 bp, validate on 2016 to 28 December 2025 at 1 bp."""
    tr = trades[[x < LOCKBOX_START for x in trades.date]]
    old, new = tr[[x < OURS_FROM for x in tr.date]], tr[[x >= OURS_FROM for x in tr.date]]
    cc = d["close"].pct_change().dropna()
    out = dict(name=name)
    for label, part, cost in (("develop", old, OLD_COST), ("validate", new, NEW_COST)):
        net = part["ret"].astype(float) - cost
        usual = float(cc[[(x < OURS_FROM) == (label == "develop") and x < LOCKBOX_START for x in cc.index]].mean())
        extra = net - part["held"] * usual
        out[label] = dict(stats(net), worst_trade_pct=round(float(part["ret"].min() * 100), 1) if len(part) else None,
                          deepest_fall_pct=deepest_fall(net),
                          above_market_bps=round(float(extra.mean() * 1e4), 1) if len(part) else None,
                          above_market_t=round(float(extra.mean() / extra.std(ddof=1) * np.sqrt(len(extra))), 2) if len(part) > 5 else None,
                          first=str(part.date.min()) if len(part) else None)
    sd, sv = out["develop"], out["validate"]
    out["clears"] = bool(sd["t"] > 2.5 and sd["n"] >= 100 and sv["mean_bps"] > 0)
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="results")
    a = p.parse_args()
    d = {}
    for s in ("SPY", "QQQ"):
        x = fetch(s)
        d[s] = x[[t < LOCKBOX_START for t in x.index]]
    vx = pd.Series(vix_history()).sort_index()
    vx = vx[[t < LOCKBOX_START for t in vx.index]]
    assert max(d["SPY"].index) < LOCKBOX_START and max(vx.index) < LOCKBOX_START, "lock-box data must not be kept"
    tests = [("V1 VIX spike, SPY", "SPY", vix_spike(d["SPY"], vx)),
             ("F2 three falls and a bounce, SPY", "SPY", three_falls(d["SPY"])),
             ("F3 three falls and a bounce, QQQ", "QQQ", three_falls(d["QQQ"])),
             ("T4 RSI bounce above the 200-day average, SPY", "SPY", rsi_trend(d["SPY"])),
             ("T5 RSI bounce above the 200-day average, QQQ", "QQQ", rsi_trend(d["QQQ"])),
             ("S6 RSI bounce with a 5% stop, SPY", "SPY", rsi_stop(d["SPY"])),
             ("S7 RSI bounce with a 5% stop, QQQ", "QQQ", rsi_stop(d["QQQ"])),
             ("M8 turn of the month held through, SPY", "SPY", turn_of_month(d["SPY"]).assign(held=4)),
             ("H9 the session before a holiday, SPY", "SPY", pre_holiday(d["SPY"])),
             ("as it stands, not counted: RSI bounce, SPY (Spring)", "SPY", rsi_bounce(d["SPY"])),
             ("as it stands, not counted: RSI bounce, QQQ (Pogo)", "QQQ", rsi_bounce(d["QQQ"]))]
    out = [judge(name, d[s], tr) for name, s, tr in tests]
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "batch24.json").write_text(json.dumps(out, indent=1, default=float))
    f = lambda x: f"{x['mean_bps']:+} bps (t {x['t']}, {x['n']}), worst {x['worst_trade_pct']}%, deepest fall {x['deepest_fall_pct']}%, above market {x['above_market_bps']:+} (t {x['above_market_t']})"
    for r in out:
        print(f"{r['name']} | develop {f(r['develop'])} | validate {f(r['validate'])} | clears {r['clears']}", flush=True)


if __name__ == "__main__":
    main()
