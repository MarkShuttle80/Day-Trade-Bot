"""Seventeenth batch: two ideas from a list Mark sent, on SPY, QQQ and IWM. Declared in research/log.md on
1 January 2027 before running. Develop and validate only: each file is cut at the lock-box as it is read.

    python batch17.py --data data --out results

Full 78-bar days only, never a scheduled early close. A signal is read at a bar's close and filled at the next bar's
open, the stop counts first inside a bar, out at 15:50, one trade a day. Bar k opens at 09:30 plus 5k minutes.
"""
import argparse
import json
from datetime import date
from pathlib import Path

import numpy as np

from batch7 import _cols, _frame, after_costs, bracket, session_vwap
from batch13 import sessions
from engine import load_bars
from research import LOCKBOX_START, stats

START, VALIDATE = date(2016, 1, 1), date(2023, 1, 1)
SYMBOLS, COST = ("SPY", "QQQ", "IWM"), 0.0001
CANDLES = range(5, 66, 3)                  # 15-minute candles closing 10:00 to 15:00
WINDOW, WAIT, LOOKBACK = 6, 6, 20


def compression(bars, squeezed=True):
    """The last 30 minutes' range is the smallest for that time of day in 20 sessions, read from 10:30 to 14:30. Follow
    the first close outside it in the next 30 minutes, stop at its far side. A newer quiet spell replaces an older
    one. squeezed=False is the control: every 30-minute range counts."""
    days = sessions(bars)
    hi = np.array([[g["high"].values[max(0, k - 5):k + 1].max() for k in range(78)] for _, g in days])
    lo = np.array([[g["low"].values[max(0, k - 5):k + 1].min() for k in range(78)] for _, g in days])
    size = hi / lo - 1
    rows = []
    for i in range(LOOKBACK, len(days)):
        d, g = days[i]
        c, quiet = g["close"].values, size[i] < size[i - LOOKBACK:i].min(axis=0)
        box = None
        for k in range(11, 60 + WAIT):     # bar 11 closes at 10:30, bar 59 at 14:30
            if box and k <= box[2] + WAIT:
                side = 1 if c[k] > box[0] else -1 if c[k] < box[1] else 0
                if side:
                    rows.append((d, bracket(g, k + 1, side, stop=box[1] if side == 1 else box[0]), 1))
                    break
            if k < 60 and (quiet[k] or not squeezed):
                box = (hi[i, k], lo[i, k], k)
    return _frame(rows)


def failed_move(bars, loud=True, mult=1.25, wait=6):
    """Bell's breakout, failing. The first 15-minute close beyond the 15-minute opening range and VWAP on volume 25% above
    the last twenty candles; if a 5-minute bar closes back inside the range in the next 30 minutes, trade against it.
    Stop at the move's extreme, target the far side of the range. loud=False is the control: ordinary volume."""
    usual = (bars["volume"].rolling(60).mean().shift(1) * 3).reindex(bars.index)
    rows = []
    for d, g in sessions(bars):
        o, h, l, c, v = _cols(g)
        vwap, base = session_vwap(g)[0], usual.loc[g.index].values
        top, bottom = h[:3].max(), l[:3].min()
        for k in CANDLES:
            side = 1 if c[k] > top and c[k] > vwap[k] else -1 if c[k] < bottom and c[k] < vwap[k] else 0
            if not side or np.isnan(base[k - 2]) or (v[k - 2:k + 1].sum() >= mult * base[k - 2]) != loud:
                continue
            for j in range(k + 1, k + 1 + wait):
                if bottom < c[j] < top:
                    stop = h[k - 2:j + 1].max() if side == 1 else l[k - 2:j + 1].min()
                    goal = bottom if side == 1 else top
                    if side * (stop - o[j + 1]) > 0 and side * (o[j + 1] - goal) > 0:
                        rows.append((d, bracket(g, j + 1, -side, stop=stop, target=goal), 1))
                    break
            break
    return _frame(rows)


RULES = [("Compression clock", compression, "control: any 30-minute range", dict(squeezed=False)),
         ("Failed move", failed_move, "control: breakouts on ordinary volume", dict(loud=False))]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data")
    p.add_argument("--out", default="results")
    a = p.parse_args()
    out, L, years = {}, [], []
    data = {s: load_bars(Path(a.data) / f"{s}.csv") for s in SYMBOLS}
    data = {s: b[b.index.date < LOCKBOX_START] for s, b in data.items()}
    for name, fn, control, other in RULES:
        for s, b in data.items():
            for label, kw in ((f"{name}, {s}", {}), (f"{name}, {s}, {control}", other)):
                raw = fn(b, **kw)
                raw["ret"] = raw["ret"].astype(float)
                r = after_costs(raw, COST)
                r = r[r.date >= START]
                dev, val = stats(r[r.date < VALIDATE]["ret"]), stats(r[r.date >= VALIDATE]["ret"])
                clears = bool(not kw and dev["t"] > 2.5 and dev["n"] >= 100 and val["mean_bps"] > 0)
                by = {int(y): round(float(g["ret"].mean()) * 1e4, 1) for y, g in r.groupby([d.year for d in r.date])}
                gross = round(float(raw["ret"].mean()) * 1e4, 2)
                out[label] = dict(develop=dev, validate=val, gross_bps=gross, clears=clears, attempt=not kw, by_year=by)
                f = lambda x: f"{x['mean_bps']:+.1f} (t {x['t']:.2f}, {x['n']} trades)"
                L.append(f"| {label} | {f(dev)} | {f(val)} | {gross:+.1f} | {'control' if kw else 'yes' if clears else 'no'} |")
                years.append(f"- {label}: " + ", ".join(f"{y}: {v:+}" for y, v in by.items()))
    meta = {s: [str(b.index[0].date()), str(b.index[-1].date()), len(set(b.index.date))] for s, b in data.items()}
    text = ["# Seventeenth batch\n", "Average basis points a trade after a 1 bp round trip. The lock-box is not read.\n", json.dumps(meta) + "\n",
            "| Rule | Develop, 2016 to 2022 | Validate, 2023 to 2025 | Before costs | Clears |", "|---|---|---|---|---|"] + L + ["\n## By year\n"] + years
    (Path(a.out) / "batch17.json").write_text(json.dumps(dict(meta=meta, rules=out), indent=1, default=float))
    (Path(a.out) / "batch17.md").write_text("\n".join(text) + "\n")
    print("\n".join(text))


if __name__ == "__main__":
    main()
