"""Dusk's successor: follow leveraged funds' forced trades late in the day, where those funds are largest.
Declared in research/log.md on 1 January 2027 before running. The lock-box is cut off as each file is read.

    python dusk2.py --data data --out results

If at 15:00 a share has moved from its prior close by more than its own average daily move over the 14 sessions
before today, go with the move from the 15:00 open to the 15:50 open.
"""
import argparse
import json
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from batch7 import FLAT, _days, _frame, after_costs
from engine import load_bars
from research import LOCKBOX_START, stats

DEVELOP, VALIDATE = date(2021, 12, 27), date(2024, 12, 26)    # as in results/research.json
SETS = {
    "1. TSLA and NVDA": (("TSLA", "NVDA"), 0.0002),
    "2. SMH": (("SMH",), 0.0001),
    "Control: BA, DIS, BAC, F": (("BA", "DIS", "BAC", "F"), 0.0002),
}


def late_flow(bars, lookback=14):
    """One row per day traded: date, ret (before costs), trades."""
    close = bars["close"].groupby(bars.index.date).last()       # every session, short ones included
    size = close.pct_change().abs().rolling(lookback).mean().shift(1)
    prev = close.shift(1)
    rows = []
    for d, g in _days(bars):
        if not size[d] > 0:
            continue
        move = g["close"].iloc[65] / prev[d] - 1                # bar 65 closes at 15:00
        if abs(move) > size[d]:
            o = g["open"].values
            rows.append((d, (1 if move > 0 else -1) * (o[FLAT] / o[66] - 1), 1))
    return _frame(rows)


def basket(frames):
    """Equal weight across whichever shares traded that day."""
    x = pd.concat(frames)
    return x.groupby("date", as_index=False)["ret"].mean()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data")
    p.add_argument("--out", default="results")
    a = p.parse_args()
    out = {}
    L = ["# Dusk's successor\n", "Average basis points per day traded, after costs. The lock-box is not read.\n",
         "| Rule | Develop | Validate | 2016 to 2021 (diagnostic) | Clears |", "|---|---|---|---|---|"]
    for name, (syms, cost) in SETS.items():
        frames = []
        for s in syms:
            b = load_bars(Path(a.data) / f"{s}.csv")
            frames.append(after_costs(late_flow(b[b.index.date < LOCKBOX_START]), cost))
        r = basket(frames)
        r["ret"] = r["ret"].astype(float)
        parts = dict(develop=r[(r.date >= DEVELOP) & (r.date < VALIDATE)], validate=r[r.date >= VALIDATE], older=r[r.date < DEVELOP])
        st = {k: stats(v["ret"]) for k, v in parts.items()}
        clears = bool(st["develop"]["t"] > 2.5 and st["develop"]["n"] >= 100 and st["validate"]["mean_bps"] > 0)
        years = {int(y): round(float(g["ret"].mean()) * 1e4, 1) for y, g in r.groupby([d.year for d in r.date])}
        out[name] = dict(st, clears=clears, by_year=years)
        f = lambda x: f"{x['mean_bps']:+.1f} (t {x['t']:.2f}, {x['n']} days)"
        L.append(f"| {name} | {f(st['develop'])} | {f(st['validate'])} | {f(st['older'])} | "
                 f"{'control' if name.startswith('Control') else 'yes' if clears else 'no'} |")
        L.append(f"<!-- {name} by year: {years} -->")
    L = [x for x in L if not x.startswith("<!--")] + ["\n## By year\n"] + [f"- {k}: {v['by_year']}" for k, v in out.items()]
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "dusk2.json").write_text(json.dumps(out, indent=1, default=float))
    (Path(a.out) / "dusk2.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
