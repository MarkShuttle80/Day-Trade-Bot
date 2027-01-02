"""Not a test, no attempt: how much the five bounce rules that passed on 2 January overlap Spring's and Pogo's trades.

For each rule, on the whole history before the lock-box: how many of its trades begin while Spring (SPY) or Pogo (QQQ)
is entering or already holding (known at the time), how many of its sessions in the market are sessions they hold too, how its daily results
move with theirs, and what the trades that begin while they are flat earned. If nearly everything overlaps, the five passes are the
same trades under other names, and running them beside Spring and Pogo only makes the same bet bigger.

    python -u overlap28.py --out results
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from batch22 import rsi_bounce, three_falls, vix_history, vix_spike
from batch24 import LOCKBOX_START, OURS_FROM, rsi_trend
from decades import fetch


def sessions(d, tr, next_open=False):
    """For each trade: the index of its first session at risk and its last. A close entry is at risk from the next
    session; an entry at the open is at risk that same session."""
    pos = {x: i for i, x in enumerate(d.index)}
    out = []
    for t in tr.itertuples():
        i = pos[t.date]
        out.append((i, i + int(t.held) - 1) if next_open else (i + 1, i + int(t.held)))
    return out


def daily_result(d, spans, next_open=False):
    """The rule's result session by session (0 when flat), from closes; the first session of an open entry runs from the open."""
    c, o = d["close"].values, d["open"].values
    r = np.zeros(len(c))
    for a, b in spans:
        for k in range(a, b + 1):
            r[k] = c[k] / (o[k] if next_open and k == a else c[k - 1]) - 1
    return r


def compare(d, tr, base, cost_of, next_open=False):
    mine, theirs = sessions(d, tr, next_open), sessions(d, base)
    held = np.zeros(len(d), dtype=bool)
    for a, b in theirs:
        held[a - 1:b + 1] = True                       # from the entry close to the exit close
    begin = np.array([held[a - 1] if not next_open else held[a] or held[a - 1] for a, _ in mine])
    any_over = np.array([held[max(a - 1, 0):b + 1].any() for a, b in mine])
    mine_days = np.zeros(len(d), dtype=bool)
    for a, b in mine:
        mine_days[a:b + 1] = True
    base_days = np.zeros(len(d), dtype=bool)
    for a, b in theirs:
        base_days[a:b + 1] = True
    x, y = daily_result(d, mine, next_open), daily_result(d, theirs)
    net = tr["ret"].values.astype(float) - np.array([cost_of(t) for t in tr.date])
    alone = net[~begin]        # split only on what is known at the entry; splitting on later overlap would pick winners
    t = lambda v: round(float(v.mean() / v.std(ddof=1) * np.sqrt(len(v))), 2) if len(v) > 5 and v.std(ddof=1) > 0 else None
    return dict(trades=int(len(tr)), begin_while_held=round(float(begin.mean()), 2), touch_at_all=round(float(any_over.mean()), 2),
                sessions_shared=round(float((mine_days & base_days).sum() / max(1, mine_days.sum())), 2),
                daily_link=round(float(np.corrcoef(x, y)[0, 1]), 2),
                all_bps=round(float(net.mean() * 1e4), 1), all_t=t(net),
                alone_trades=int(len(alone)), alone_bps=round(float(alone.mean() * 1e4), 1) if len(alone) else None, alone_t=t(alone),
                alone_a_year=round(len(alone) / ((d.index[-1] - d.index[0]).days / 365.25), 1))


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
    cost = lambda day: 0.0005 if day < OURS_FROM else 0.0001
    base = {s: rsi_bounce(d[s]) for s in d}
    rows = [("VIX spike, SPY", "SPY", vix_spike(d["SPY"], vx), True), ("Three falls, SPY", "SPY", three_falls(d["SPY"]), False),
            ("Three falls, QQQ", "QQQ", three_falls(d["QQQ"]), False),
            ("RSI bounce above the 200-day average, SPY", "SPY", rsi_trend(d["SPY"]), False),
            ("RSI bounce above the 200-day average, QQQ", "QQQ", rsi_trend(d["QQQ"]), False)]
    out = [dict(name=n, against="Spring" if s == "SPY" else "Pogo", **compare(d[s], tr, base[s], cost, nxt)) for n, s, tr, nxt in rows]
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "overlap28.json").write_text(json.dumps(out, indent=1, default=float))
    for r in out:
        print(json.dumps(r), flush=True)


if __name__ == "__main__":
    main()
