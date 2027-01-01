"""Twelfth research batch: ideas from outside all earlier thinking (Mark, 1 January 2027). None is a momentum
trade on an index fund. Declared in research/log.md before running. Develop and validate only: the lock-box
(29 December 2025 onwards) is removed in `main` before any rule sees the data.

    python batch12.py --data data --out results

Common rules, as in earlier batches: 5-minute bars, full 78-bar days only, a signal is read at a bar's close and
filled at the next bar's open, the stop counts first when one bar touches both stop and target, positions leave
at the open of the 15:50 bar. Bar k opens at 09:30 plus 5k minutes. Each rule returns one row per day traded:
date, ret (before costs, on the whole pot), trades (the number of round-trip costs to charge).
"""
import argparse
import json
import math
from datetime import date, time, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from batch7 import FLAT, _cols, _days, _frame, after_costs, bracket

LOCKBOX_START = date(2025, 12, 29)
SECTORS = ("XLK", "XLF", "XLE", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB", "XLRE", "XLC")
BASKET = ("AMD", "NFLX", "INTC", "BA", "DIS", "BAC", "F", "BABA", "MU", "COIN")   # the ten busy shares of batch 11
TEN = 5      # the bar that closes at 10:00
HALF_TWO = 59   # the bar that closes at 14:30


# ------------------------------------------------------------------ P1 gold by day

def short_by_day(bars, only_after_gap_up=False):
    """Short from the 09:35 open to the 15:50 open, every day, or only on days that opened above the prior close."""
    days, rows = _days(bars), []
    for i in range(1, len(days)):
        d, g = days[i]
        o = g["open"].values
        if only_after_gap_up and not o[0] > days[i - 1][1]["close"].iloc[-1]:
            continue
        rows.append((d, -(o[FLAT] / o[1] - 1), 1))
    return _frame(rows)


# ------------------------------------------------------------------ P2 sector leaders and laggards

def sector_rank(data, entry_bar=TEN + 1, n=2, detail=False):
    """At 10:00 rank every sector fund that has a full day by its return since the prior close. Long the top n and
    short the bottom n, equal weight, half the pot each side, from `entry_bar`'s open to the 15:50 open.
    One round-trip cost is charged on the whole pot (`trades` = 1)."""
    by_day = {s: dict(_days(b)) for s, b in data.items()}
    prev_close = {s: {d: c for d, c in zip(list(m)[1:], [g["close"].iloc[-1] for g in list(m.values())[:-1]])}
                  for s, m in by_day.items()}
    rows, picks = [], {}
    for d in sorted(set().union(*[set(m) for m in by_day.values()])):
        ranked = []
        for s, m in by_day.items():
            if d in m and d in prev_close[s]:
                g = m[d]
                ranked.append((g["close"].values[TEN] / prev_close[s][d] - 1, s))
        if len(ranked) < 2 * n + 2:       # need a real cross-section
            continue
        ranked.sort()
        short, long_ = [s for _, s in ranked[:n]], [s for _, s in ranked[-n:]]
        move = lambda s: by_day[s][d]["open"].values[FLAT] / by_day[s][d]["open"].values[entry_bar] - 1
        rows.append((d, (np.mean([move(s) for s in long_]) - np.mean([move(s) for s in short])) / 2, 1))
        picks[d] = (tuple(sorted(long_)), tuple(sorted(short)))
    return (_frame(rows), picks) if detail else _frame(rows)


# ------------------------------------------------------------------ P3 Friday pinning

def nearest_strike(px):
    step = 5.0 if px > 100 else 2.5 if px >= 25 else None
    return None if step is None else round(px / step) * step


def third_friday(d):
    return d.weekday() == 4 and 15 <= d.day <= 21


def pinning(data, weekday=4, only_third=False, near=0.003, far=0.010, stop_at=0.015, detail=False):
    """On the chosen weekday, at 14:30: a share between 0.3% and 1.0% from its nearest strike is traded towards the
    strike from the 14:35 open. Out at the strike, at 1.5% from the strike on the wrong side, or at the 15:50 open.
    The pot is split equally among the shares that qualify that day; `trades` = 1 cost on the whole pot."""
    per_day, calls = {}, {}
    for s, bars in data.items():
        for d, g in _days(bars):
            if d.weekday() != weekday or (only_third and not third_friday(d)):
                continue
            px = g["close"].values[HALF_TWO]
            k = nearest_strike(px)
            if k is None:
                continue
            gap = px / k - 1
            if not near <= abs(gap) <= far:
                continue
            side = -1 if gap > 0 else 1
            stop = k * (1 + stop_at) if gap > 0 else k * (1 - stop_at)
            per_day.setdefault(d, []).append(bracket(g, HALF_TWO + 1, side, stop=stop, target=k))
            calls[(d, s)] = (side, k)
    rows = [(d, float(np.mean(v)), 1) for d, v in sorted(per_day.items())]
    return (_frame(rows), calls) if detail else _frame(rows)


# ------------------------------------------------------------------ P5 bitcoin's weekend

def weekend_moves(btc):
    """{Monday (or first session after a weekend): bitcoin's return from Friday 16:00 to 09:00 New York that day}.
    `btc` is hourly closes indexed by the bar's START in New York time; a bar's close is known one hour later, so
    the last bar used starts at 08:00 and the Friday anchor is the bar that starts at 15:00."""
    close_at = btc["close"].copy()
    close_at.index = close_at.index + pd.Timedelta(hours=1)      # index by the time the close became known
    out = {}
    days = sorted(set(close_at.index.date))
    for d in days:
        if d.weekday() != 0:
            continue
        fri = d - timedelta(days=3)
        a = close_at[close_at.index <= pd.Timestamp.combine(fri, time(16, 0)).tz_localize(close_at.index.tz)]
        b = close_at[close_at.index <= pd.Timestamp.combine(d, time(9, 0)).tz_localize(close_at.index.tz)]
        if len(a) and len(b) and (b.index[-1] - a.index[-1]) > pd.Timedelta(hours=48) \
                and a.index[-1].date() == fri and b.index[-1].date() == d:
            out[d] = float(b.iloc[-1] / a.iloc[-1] - 1)
    return out


def weekend_short(bars_list, moves, below=-0.03):
    """After a weekend fall in bitcoin beyond `below`: short from the 09:35 open to the 15:50 open, equal weight
    across the symbols given."""
    maps = [dict(_days(b)) for b in bars_list]
    rows = []
    for d, mv in sorted(moves.items()):
        if mv > below:
            continue
        got = [m[d]["open"].values for m in maps if d in m]
        if len(got) == len(maps):
            rows.append((d, float(np.mean([-(o[FLAT] / o[1] - 1) for o in got])), 1))
    return _frame(rows)


# ------------------------------------------------------------------ run

def stats(r):
    r = pd.Series(r, dtype=float).dropna()
    n = len(r)
    if n < 5:
        return dict(n=n, mean_bps=0.0, win=0.0, t=0.0, total_pct=0.0)
    sd = r.std()
    return dict(n=n, mean_bps=round(r.mean() * 1e4, 2), win=round(float((r > 0).mean()), 3),
                t=round(r.mean() / (sd / math.sqrt(n)), 2) if sd > 0 else 0.0, total_pct=round(r.sum() * 100, 1))


def report(name, df, cost, dev_end, note=""):
    net = after_costs(df, cost)
    dev, val = net[net.date < dev_end], net[net.date >= dev_end]
    years = {int(y): round(float(g["ret"].mean()) * 1e4, 1) for y, g in net.groupby(net["date"].map(lambda x: x.year).astype(int))}
    return dict(strategy=name, cost_bps=round(cost * 1e4, 1), dev=stats(dev["ret"]), val=stats(val["ret"]),
                gross_bps=round(float(df["ret"].mean()) * 1e4, 2) if len(df) else 0.0, by_year=years, note=note)


def load(folder, sym):
    from engine import load_bars
    p = Path(folder) / f"{sym}.csv"
    if not p.exists():
        return None
    b = load_bars(p)
    return b[b.index.date < LOCKBOX_START]          # the lock-box is never loaded


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data")
    p.add_argument("--out", default="results")
    a = p.parse_args()
    out, meta = [], {}
    need = {"GLD", "GDX", "QQQ", "IWM", "MSTR", *SECTORS, *BASKET}
    d = {s: b for s in sorted(need) if (b := load(a.data, s)) is not None and len(b)}
    meta["symbols"] = {s: [str(b.index[0].date()), str(b.index[-1].date()), len(set(b.index.date))] for s, b in d.items()}
    ref = d.get("GLD") if "GLD" in d else next(iter(d.values()))
    days = sorted(set(ref.index.date))
    dev_end = days[int(len(days) * 0.75)]
    meta["develop_to"], meta["validate_to"] = str(dev_end), str(LOCKBOX_START)

    if "GLD" in d:
        out.append(report("P1 gold by day: short GLD 09:35 to 15:50, every day", short_by_day(d["GLD"]), 0.0001, dev_end))
        out.append(report("P1 gold by day: short GLD only after a higher open", short_by_day(d["GLD"], True), 0.0001, dev_end))
    if "GDX" in d:
        out.append(report("P1 gold by day: short GDX 09:35 to 15:50, every day", short_by_day(d["GDX"]), 0.0002, dev_end))
    sec = {s: d[s] for s in SECTORS if s in d}
    if len(sec) >= 8:
        out.append(report("P2 sector leaders and laggards, 10:05 to 15:50", sector_rank(sec), 0.00015, dev_end))
        out.append(report("P2 sector leaders and laggards, 15:30 to 15:50", sector_rank(sec, entry_bar=72), 0.00015, dev_end))
    bas = {s: d[s] for s in BASKET if s in d}
    if len(bas) >= 8:
        out.append(report("P3 Friday pinning, all Fridays", pinning(bas), 0.0002, dev_end))
        out.append(report("P3 Friday pinning, third Fridays only", pinning(bas, only_third=True), 0.0002, dev_end))
        for wd, nm in enumerate(("Monday", "Tuesday", "Wednesday", "Thursday")):
            out.append(report(f"P3 placebo, not counted: the same rule on {nm}s", pinning(bas, weekday=wd), 0.0002, dev_end,
                              note="placebo"))
    btc_file = Path(a.data) / "BTCUSD_1h.csv"
    if btc_file.exists():
        btc = pd.read_csv(btc_file)
        btc["timestamp"] = pd.to_datetime(btc["timestamp"], utc=True).dt.tz_convert("America/New_York")
        btc = btc.set_index("timestamp").sort_index()
        btc = btc[btc.index.date < LOCKBOX_START]
        mv = weekend_moves(btc)
        meta["bitcoin"] = dict(first=str(btc.index[0].date()), mondays=len(mv), below_minus_3pct=sum(v <= -0.03 for v in mv.values()))
        for nm, syms, cost in (("QQQ", ["QQQ"], 0.0001), ("IWM", ["IWM"], 0.0001), ("COIN and MSTR", ["COIN", "MSTR"], 0.0006)):
            if all(s in d for s in syms):
                out.append(report(f"P5 bitcoin's weekend down 3% or more: short {nm} on Monday",
                                  weekend_short([d[s] for s in syms], mv), cost, dev_end))
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "batch12.json").write_text(json.dumps(dict(meta=meta, results=out), indent=1))
    lines = ["# Twelfth batch, outside earlier thinking\n", f"Develop to {dev_end}, validate to {LOCKBOX_START}. Basis points a day traded, after costs.\n",
             "| Rule | Cost | Develop | t | Days | Validate | t | Days | By year |", "|---|---|---|---|---|---|---|---|---|"]
    for r in out:
        lines.append(f"| {r['strategy']} | {r['cost_bps']} | {r['dev']['mean_bps']} | {r['dev']['t']} | {r['dev']['n']} | "
                     f"{r['val']['mean_bps']} | {r['val']['t']} | {r['val']['n']} | "
                     + ", ".join(f"{y}: {v:+}" for y, v in r["by_year"].items()) + " |")
    (Path(a.out) / "batch12.md").write_text("\n".join(lines) + "\n\n" + json.dumps(meta) + "\n")
    print("\n".join(lines))
    print(json.dumps(meta))


if __name__ == "__main__":
    main()
