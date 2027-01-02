"""Twenty-seventh research batch, 2 January 2027: the UK morning, on one-minute history that turned out to be free.

Mark sent four groups of UK ideas. The ones that can be written as a fixed rule and tested on the history we can get
(`duka.py`: the UK 100 index, GBP/USD and EUR/GBP, one-minute prices) are below. Declared in research/log.md before
running. Develop on 2016 to 2022, validate on 2023 to 26 December 2025; 2026 is not downloaded.

These markets are traded as spread bets or CFDs, both ways, with leverage. Costs charged per round trip: 2 bp on
the UK 100 (about 1.5 index points), 1.5 bp on GBP/USD (about 2 pips), 2 bp on EUR/GBP. All times are London time.
"Usual" is the average of the prior 20 sessions.

  F1  UK 100 opening range: the high and low of 08:00 to 08:30. First 5-minute close beyond it between 08:30 and
      10:30: trade that way. Stop on a 5-minute close back through the far side of the range. Out at 16:25.
  F2  UK 100 mid-morning fade: at 10:00, if the index has moved from the 08:00 open by at least its usual amount,
      trade against the move until 13:00.
  F3  Sterling filter: at 09:00, GBP/USD has moved since 07:00 by at least its usual amount and the UK 100 has moved
      since 08:00 by less than half its usual amount. Trade the UK 100 AGAINST sterling's move until 12:00.
  X1  GBP/USD London breakout: the high and low of 00:00 to 07:00. First 15-minute close beyond it between 07:00 and
      09:00: trade that way. Stop on a 15-minute close back inside past the range's middle. Out at 12:00.
  X2  GBP/USD sweep and fade: between 07:00 and 09:00 a 15-minute bar trades beyond that range and closes back
      inside it: trade back towards the middle. Stop on a 15-minute close beyond the bar's extreme. Out at 12:00.
  X3  EUR/GBP band fade: between 09:00 and 15:00 a 15-minute close more than 2 standard deviations from the average
      of the last 20 bars: trade back. Out at the first close across that average, or at 16:00. One trade a day.

    python -u batch27.py --out results
"""
import argparse
import json
from datetime import date, time
from pathlib import Path

import numpy as np
import pandas as pd

from batch12 import stats

FIRST, DEV_END, LAST = date(2016, 1, 4), date(2023, 1, 1), date(2025, 12, 26)
LOOK = 20


def by_day(b):
    return {d: g for d, g in b.groupby(b.index.date)}


def at(g, hhmm):
    """The last close at or before hh:mm on this day, or None."""
    h, m = map(int, hhmm.split(":"))
    x = g[g.index.time < time(h, m)]
    return float(x["close"].iloc[-1]) if len(x) else None


def window(g, a, b):
    ha, ma = map(int, a.split(":"))
    hb, mb = map(int, b.split(":"))
    return g[(g.index.time >= time(ha, ma)) & (g.index.time < time(hb, mb))]


def usual(series, look=LOOK):
    s = pd.Series(series).sort_index()
    return s.abs().rolling(look).mean().shift(1)


def range_break(b, rng=("08:00", "08:30"), watch=("08:30", "10:30"), out="16:25", stop="far"):
    """F1 and X1. stop='far': a close back through the far side of the range; 'middle': back past its middle."""
    rows = []
    for d, g in by_day(b).items():
        r, w = window(g, *rng), window(g, watch[0], out)
        if len(r) < 3 or len(w) < 6:
            continue
        hi, lo = r["high"].max(), r["low"].min()
        if hi <= lo:
            continue
        side, entry = 0, None
        h2, m2 = map(int, watch[1].split(":"))
        for t, bar in w.iterrows():
            if side == 0:
                if t.time() >= time(h2, m2):
                    break
                if bar["close"] > hi or bar["close"] < lo:
                    side, entry = (1 if bar["close"] > hi else -1), bar["close"]
                continue
            line = (lo if side == 1 else hi) if stop == "far" else (hi + lo) / 2
            if side * (bar["close"] - line) < 0:
                rows.append((d, side * (bar["close"] / entry - 1), 1))
                side = 2
                break
        if side in (1, -1):
            rows.append((d, side * (float(w["close"].iloc[-1]) / entry - 1), 1))
    return pd.DataFrame(rows, columns=["date", "ret", "trades"])


def morning_fade(b, start="08:00", read="10:00", out="13:00"):
    """F2."""
    days = by_day(b)
    move = {}
    for d, g in days.items():
        w = window(g, start, read)
        if len(w) >= 6:
            move[d] = float(w["close"].iloc[-1]) / float(w["open"].iloc[0]) - 1
    norm = usual(move)
    rows = []
    for d, m in move.items():
        w = window(days[d], read, out)
        if len(w) >= 6 and np.isfinite(norm.get(d, np.nan)) and abs(m) >= norm[d] and m != 0:
            rows.append((d, -np.sign(m) * (float(w["close"].iloc[-1]) / float(w["open"].iloc[0]) - 1), 1))
    return pd.DataFrame(rows, columns=["date", "ret", "trades"])


def sterling_filter(idx, fx, out="12:00"):
    """F3."""
    di, dx = by_day(idx), by_day(fx)
    fxm, im = {}, {}
    for d in sorted(set(di) & set(dx)):
        a, b_ = window(dx[d], "07:00", "09:00"), window(di[d], "08:00", "09:00")
        if len(a) >= 6 and len(b_) >= 6:
            fxm[d] = float(a["close"].iloc[-1]) / float(a["open"].iloc[0]) - 1
            im[d] = float(b_["close"].iloc[-1]) / float(b_["open"].iloc[0]) - 1
    nf, ni = usual(fxm), usual(im)
    rows = []
    for d in fxm:
        w = window(di[d], "09:00", out)
        if len(w) >= 6 and np.isfinite(nf.get(d, np.nan)) and np.isfinite(ni.get(d, np.nan)) and abs(fxm[d]) >= nf[d] and abs(im[d]) < 0.5 * ni[d]:
            rows.append((d, -np.sign(fxm[d]) * (float(w["close"].iloc[-1]) / float(w["open"].iloc[0]) - 1), 1))
    return pd.DataFrame(rows, columns=["date", "ret", "trades"])


def sweep_fade(b, rng=("00:00", "07:00"), watch=("07:00", "09:00"), out="12:00"):
    """X2."""
    rows = []
    for d, g in by_day(b).items():
        r, w = window(g, *rng), window(g, watch[0], out)
        if len(r) < 12 or len(w) < 6:
            continue
        hi, lo = r["high"].max(), r["low"].min()
        side, entry, edge = 0, None, None
        h2, m2 = map(int, watch[1].split(":"))
        for t, bar in w.iterrows():
            if side == 0:
                if t.time() >= time(h2, m2):
                    break
                if bar["high"] > hi and bar["close"] < hi:
                    side, entry, edge = -1, bar["close"], bar["high"]
                elif bar["low"] < lo and bar["close"] > lo:
                    side, entry, edge = 1, bar["close"], bar["low"]
                continue
            if side * (bar["close"] - edge) < 0:
                rows.append((d, side * (bar["close"] / entry - 1), 1))
                side = 2
                break
        if side in (1, -1):
            rows.append((d, side * (float(w["close"].iloc[-1]) / entry - 1), 1))
    return pd.DataFrame(rows, columns=["date", "ret", "trades"])


def band_fade(b, n=20, k=2.0, watch=("09:00", "15:00"), out="16:00"):
    """X3."""
    mean, sd = b["close"].rolling(n).mean(), b["close"].rolling(n).std()
    rows = []
    for d, g in by_day(b).items():
        w = window(g, watch[0], out)
        side, entry = 0, None
        h2, m2 = map(int, watch[1].split(":"))
        for t, bar in w.iterrows():
            mu, s = mean.get(t, np.nan), sd.get(t, np.nan)
            if not (np.isfinite(mu) and np.isfinite(s) and s > 0):
                continue
            if side == 0:
                if t.time() >= time(h2, m2):
                    break
                if abs(bar["close"] - mu) > k * s:
                    side, entry = (-1 if bar["close"] > mu else 1), bar["close"]
                continue
            if side * (bar["close"] - mu) >= 0:
                rows.append((d, side * (bar["close"] / entry - 1), 1))
                side = 2
                break
        if side in (1, -1):
            rows.append((d, side * (float(w["close"].iloc[-1]) / entry - 1), 1))
    return pd.DataFrame(rows, columns=["date", "ret", "trades"])


def judge(name, tr, cost):
    net = tr.assign(net=tr["ret"].astype(float) - cost)
    dev, val = net[[x < DEV_END for x in net.date]], net[[x >= DEV_END for x in net.date]]
    sd, sv = stats(dev["net"]), stats(val["net"])
    by = {str(y): round(float(g["net"].mean() * 1e4), 1) for y, g in net.groupby([x.year for x in net.date])}
    return dict(name=name, cost_bps=cost * 1e4, before_costs_bps=round(float(tr["ret"].mean() * 1e4), 2) if len(tr) else 0.0,
                develop=sd, validate=sv, by_year=by, clears=bool(sd["t"] > 2.5 and sd["n"] >= 100 and sv["mean_bps"] > 0))


def main():
    from duka import bars, minutes
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="results")
    a = p.parse_args()
    got, short = {}, []
    for pair in ("GBRIDXGBP", "GBPUSD", "EURGBP"):          # fetch what can be fetched for all three before judging anything
        try:
            got[pair] = minutes(pair, FIRST, LAST)
        except SystemExit as e:
            short.append(str(e))
    if short:
        raise SystemExit("History not complete yet, nothing judged: " + " | ".join(short))
    uk, gu, eg = got["GBRIDXGBP"], got["GBPUSD"], got["EURGBP"]
    assert max(uk.index.date) < date(2025, 12, 29), "lock-box data must not be loaded"
    uk5, gu5, gu15, eg15 = bars(uk, "5min"), bars(gu, "5min"), bars(gu, "15min"), bars(eg, "15min")
    uk5 = uk5[(uk5.index.time >= time(7, 0)) & (uk5.index.time < time(17, 0))]          # only the London day is used
    tests = [("F1 UK 100 opening range breakout", lambda: range_break(uk5), 0.0002),
             ("F2 UK 100 mid-morning fade", lambda: morning_fade(uk5), 0.0002),
             ("F3 UK 100 against sterling when the index has not moved", lambda: sterling_filter(uk5, gu5[(gu5.index.time >= time(6, 0)) & (gu5.index.time < time(10, 0))]), 0.0002),
             ("X1 GBP/USD London breakout", lambda: range_break(gu15, ("00:00", "07:00"), ("07:00", "09:00"), "12:00", "middle"), 0.00015),
             ("X2 GBP/USD sweep and fade", lambda: sweep_fade(gu15), 0.00015),
             ("X3 EUR/GBP band fade", lambda: band_fade(eg15), 0.0002)]
    out = []
    Path(a.out).mkdir(exist_ok=True)
    for name, rule, cost in tests:
        r = judge(name, rule(), cost)
        out.append(r)
        print(f"{r['name']} | before costs {r['before_costs_bps']} | develop {r['develop']} | validate {r['validate']} | {r['by_year']} | clears {r['clears']}", flush=True)
        (Path(a.out) / "batch27.json").write_text(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
