"""Twentieth research batch, 1 January 2027: three of five ideas Mark sent (European close, mega-cap breadth, VIX
against price). Each trades one fund at 1 bp a round trip, so a small effect is not eaten by a basket's costs.
Declared in research/log.md before running. Develop and validate only: nothing from the lock-box is downloaded.

30-minute bars from January 2016, full 13-bar days only. Bar k opens at 09:30 plus 30k minutes. A signal is read at
a bar's close and filled at the next bar's open. "Usual" means the average of the prior 20 sessions.

E. European close reversal. Reason: European desks square their US positions by 11:30 New York, so a morning push
   they helped make gives some back in the next hour. The other side is whoever chased the morning move.
   At 11:30, if the fund has moved from the open by at least its usual morning amount, trade against it from 11:30
   to 12:30.  (1) SPY  (2) QQQ.  Control, not counted: the same rule read at 13:00 and held to 14:00.

M. Mega-cap breadth on QQQ, six shares: NVDA, AAPL, MSFT, AMZN, META, GOOGL. Reason: the fund cannot hold a move its
   largest holdings are not making; index buyers pushing the fund without the shares get arbitraged back.
   Signal: first bar closing 10:30 to 14:30 at which QQQ closes at a new high for the day (above the open) or a new
   low (below it). Out at 15:30.
     (3) hollow: at a new high with four or more of the six down on the day, short QQQ; mirror at a new low.
     (4) in step: at a new high with five or more of the six up on the day, buy QQQ; mirror at a new low.

V. VIX against price on SPY, using VIXY (a fund of VIX futures) because the index itself is not in our data.
   Reason: when the price of protection stops rising as shares fall, forced hedging is spent.
     (5) first bar closing 10:30 to 14:30 at which SPY closes at a new low for the day while VIXY falls over that
         same bar: buy SPY. New high while VIXY rises: short SPY. Out at 15:30.

    python -u batch20.py --out results
"""
import argparse
import json
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from batch12 import report
from batch19 import LAST, LOOK, fetch

MEGA = ("NVDA", "AAPL", "MSFT", "AMZN", "META", "GOOGL")
SYMBOLS = ("SPY", "QQQ", "VIXY") + MEGA


def euro_close(t, read=3, hold=2):
    """Against the move from the open to the close of bar `read`, when it is at least its usual size. In at the
    next bar's open, out `hold` bars later."""
    move = t["close"][read] / t["open"][0] - 1
    norm = move.abs().rolling(LOOK).mean().shift(1)
    rows = []
    for d in move.index:
        if np.isfinite(norm[d]) and abs(move[d]) >= norm[d] and move[d] != 0:
            side = -1.0 if move[d] > 0 else 1.0
            rows.append((d, side * (t["open"].at[d, read + 1 + hold] / t["open"].at[d, read + 1] - 1), 1))
    return pd.DataFrame(rows, columns=["date", "ret", "trades"])


def extreme(t, d, k):
    """+1 if bar k's close is the day's highest close so far and above the open, -1 if the lowest and below it."""
    c = t["close"].loc[d].values
    if c[k] > c[:k].max() and c[k] > t["open"].at[d, 0]:
        return 1
    if c[k] < c[:k].min() and c[k] < t["open"].at[d, 0]:
        return -1
    return 0


def breadth(q, megas, mode="hollow", detail=False):
    prior = [m["close"][LAST].shift(1) for m in megas]
    rows, seen = [], {}
    for d in q["close"].index:
        if any(d not in m["close"].index or not np.isfinite(p.get(d, np.nan)) for m, p in zip(megas, prior)):
            continue
        for k in range(1, 10):                       # bars closing 10:30 to 14:30
            e = extreme(q, d, k)
            if not e:
                continue
            up = sum(m["close"].at[d, k] > p[d] for m, p in zip(megas, prior))
            down = sum(m["close"].at[d, k] < p[d] for m, p in zip(megas, prior))
            against, with_it = (down, up) if e > 0 else (up, down)
            side = -e if (mode == "hollow" and against >= 4) else e if (mode == "in step" and with_it >= 5) else 0
            if side:
                rows.append((d, side * (q["open"].at[d, LAST] / q["open"].at[d, k + 1] - 1), 1))
                seen[d] = (k, side)
                break
    df = pd.DataFrame(rows, columns=["date", "ret", "trades"])
    return (df, seen) if detail else df


def vix_against_price(s, v, detail=False):
    vr = v["close"] / v["open"] - 1
    rows, seen = [], {}
    for d in s["close"].index:
        if d not in vr.index:
            continue
        for k in range(1, 10):
            e = extreme(s, d, k)
            if (e < 0 and vr.at[d, k] < 0) or (e > 0 and vr.at[d, k] > 0):
                side = -float(e)
                rows.append((d, side * (s["open"].at[d, LAST] / s["open"].at[d, k + 1] - 1), 1))
                seen[d] = (k, side)
                break
    df = pd.DataFrame(rows, columns=["date", "ret", "trades"])
    return (df, seen) if detail else df


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="results")
    a = p.parse_args()
    d = fetch(SYMBOLS)
    missing = [s for s in SYMBOLS if s not in d]
    if missing:
        raise SystemExit(f"no bars for {missing}")
    days = list(d["SPY"]["open"].index)
    assert max(days) < datetime(2025, 12, 29).date(), "lock-box data must not be loaded"
    dev_end = days[int(len(days) * 0.75)]
    megas = [d[s] for s in MEGA]
    out = [report("E1 European close reversal: SPY", euro_close(d["SPY"]), 0.0001, dev_end),
           report("E2 European close reversal: QQQ", euro_close(d["QQQ"]), 0.0001, dev_end),
           report("E control, not counted: SPY read at 13:00", euro_close(d["SPY"], read=6), 0.0001, dev_end, note="control"),
           report("E control, not counted: QQQ read at 13:00", euro_close(d["QQQ"], read=6), 0.0001, dev_end, note="control"),
           report("M3 hollow move: QQQ against its six largest shares", breadth(d["QQQ"], megas, "hollow"), 0.0001, dev_end),
           report("M4 in-step move: QQQ with its six largest shares", breadth(d["QQQ"], megas, "in step"), 0.0001, dev_end),
           report("V5 VIX against price: SPY with VIXY", vix_against_price(d["SPY"], d["VIXY"]), 0.0001, dev_end)]
    meta = dict(first=str(days[0]), last=str(days[-1]), days=len(days), develop_to=str(dev_end),
                bars={s: len(d[s]["open"]) for s in SYMBOLS})
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "batch20.json").write_text(json.dumps(dict(meta=meta, results=out), indent=1, default=float))
    print(json.dumps(meta))
    for r in out:
        print(r["strategy"], "| gross", r["gross_bps"], "| dev", {k: float(v) for k, v in r["dev"].items()},
              "| val", {k: float(v) for k, v in r["val"].items()}, "|", r["by_year"])


if __name__ == "__main__":
    main()
