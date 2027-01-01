"""Fifteenth research batch, 1 January 2027: two ideas built on how large orders are allowed or scheduled to trade.
Declared in research/log.md before running. Develop and validate only: nothing from the lock-box (29 December 2025
onwards) is downloaded. 30-minute bars from January 2016.

B1. Buyback windows. Reason: a company buying back its own shares under the SEC's safe-harbour rule (10b-18) may not
    buy at the open or in the last part of the day, and most stop buying altogether in a blackout that runs from
    a few weeks before results until just after. So on days when the window is open there is a patient buyer in the
    middle of the day, and on blackout days there is not. The other side is anyone selling into that bid.
    Rule: 25 of the largest repurchasers, fixed below. Blackout for a company is the 35 calendar days before each
    results reaction day, that day, and the next session. On open-window days hold the share from the 10:00 open
    to the 15:30 open and short SPY over the same hours in the same size. Each day's shares split the pot.
    3 bp a round trip for the pair. Placebo, reported and not counted: the same trade on blackout days.

B2. Same time tomorrow. Reason: institutions that split large orders trade at the same time each day, so a share's
    return in a given half hour tends to repeat in that half hour on later days (Heston, Korajczyk and Sadka, 2010).
    The effect is strongest in the last half hour. Rule: about 120 large shares. For each share, average its
    15:30 to 16:00 return over the prior 20 sessions (15 at least). At 15:30 buy the top tenth and short the
    bottom tenth, equal weight, and leave at the close. 4 bp a round trip.

    python -u batch15.py --out results
"""
import argparse
import json
import math
import os
import time
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from news_moves import UNIVERSE

BUYERS = ("AAPL GOOGL META MSFT JPM BAC WFC C GS MS ORCL CSCO QCOM V MA HD LOW XOM CVX UNH BKNG AMGN GILD UNP MCD").split()
BLACKOUT_DAYS, B1_COST, B2_COST = 35, 0.0003, 0.0004
LOOK, MIN_LOOK, TENTH = 20, 15, 0.10


def slots(bars):
    """{date: {'HH:MM': (open, close)}} for full 13-bar sessions of 30-minute bars indexed by New York time."""
    out = {}
    for d, g in bars.groupby(bars.index.date):
        if len(g) == 13:
            out[d] = {t.strftime("%H:%M"): (o, c) for t, o, c in zip(g.index, g["open"].values, g["close"].values)}
    return out


def blackout_days(reaction_days, sessions, before=BLACKOUT_DAYS):
    """The set of sessions on which a company is taken to be out of the market."""
    pos = {d: i for i, d in enumerate(sessions)}
    out = set()
    for r in reaction_days:
        out |= {d for d in sessions if r - timedelta(days=before) <= d <= r}
        if r in pos and pos[r] + 1 < len(sessions):
            out.add(sessions[pos[r] + 1])
    return out


def buyback(day_slots, spy_slots, black, open_window=True):
    """One row per day: the equal-weight return of shares whose window is open (or shut, for the placebo), 10:00 open
    to 15:30 open, less SPY over the same hours."""
    rows = []
    for d in sorted(spy_slots):
        hedge = spy_slots[d]["15:30"][0] / spy_slots[d]["10:00"][0] - 1
        got = [s[d]["15:30"][0] / s[d]["10:00"][0] - 1 for t, s in day_slots.items()
               if d in s and ((d in black.get(t, set())) != open_window)]
        if got:
            rows.append((d, float(np.mean(got) - hedge), 1, len(got)))
    return pd.DataFrame(rows, columns=["date", "ret", "trades", "names"])


def same_time(day_slots, sessions, look=LOOK, min_look=MIN_LOOK, tenth=TENTH, detail=False):
    """One row per day: half of (top tenth minus bottom tenth) in the last half hour, ranked on each share's average
    last-half-hour return over the prior `look` sessions. Today's own last half hour is never in the ranking."""
    last = {t: {d: s[d]["15:30"][1] / s[d]["15:30"][0] - 1 for d in s} for t, s in day_slots.items()}
    rows, picks = [], {}
    for i, d in enumerate(sessions):
        prior = sessions[max(0, i - look):i]
        score = {}
        for t, r in last.items():
            if d in r:
                hist = [r[p] for p in prior if p in r]
                if len(hist) >= min_look:
                    score[t] = float(np.mean(hist))
        n = int(len(score) * tenth)
        if n < 5:
            continue
        ranked = sorted(score, key=lambda t: (score[t], t))
        lo, hi = ranked[:n], ranked[-n:]
        rows.append((d, float(np.mean([last[t][d] for t in hi]) - np.mean([last[t][d] for t in lo])) / 2, 1))
        picks[d] = (tuple(hi), tuple(lo))
    df = pd.DataFrame(rows, columns=["date", "ret", "trades"])
    return (df, picks) if detail else df


def stats(r):
    r = pd.Series(r, dtype=float).dropna()
    n = len(r)
    if n < 5:
        return dict(n=n, mean_bps=0.0, win=0.0, t=0.0, total_pct=0.0)
    sd = r.std()
    return dict(n=n, mean_bps=round(float(r.mean()) * 1e4, 2), win=round(float((r > 0).mean()), 3),
                t=round(float(r.mean() / (sd / math.sqrt(n))), 2) if sd > 0 else 0.0, total_pct=round(float(r.sum()) * 100, 1))


def report(name, df, cost, dev_end, note=""):
    net = df["ret"] - cost
    years = {int(y): round(float(v) * 1e4, 1) for y, v in net.groupby(df["date"].map(lambda x: x.year)).mean().items()}
    return dict(strategy=name, cost_bps=round(cost * 1e4, 1), dev=stats(net[df.date < dev_end]), val=stats(net[df.date >= dev_end]),
                gross_bps=round(float(df["ret"].mean()) * 1e4, 2) if len(df) else 0.0, by_year=years, note=note)


def main():
    import earnings_day as ed
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="results")
    a = p.parse_args()
    ed.START = "2016-01-04"
    NY, UTC, BOX = ed.NY, ed.UTC, ed.LOCKBOX_START
    client = StockHistoricalDataClient(os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"])
    first, last = datetime(2016, 1, 4, tzinfo=NY), datetime(BOX.year, BOX.month, BOX.day, tzinfo=NY) - timedelta(minutes=1)

    def half_hours(sym):
        for n in range(4):
            try:
                time.sleep(0.35)
                df = client.get_stock_bars(StockBarsRequest(symbol_or_symbols=sym, timeframe=TimeFrame(30, TimeFrameUnit.Minute),
                                                            start=first, end=last, feed=DataFeed.SIP, adjustment=Adjustment.SPLIT)).df
                if df is None or not len(df):
                    return None
                df = df.droplevel(0)
                df.index = df.index.tz_convert(NY)
                df = df[["open", "close"]].astype(float).between_time("09:30", "15:30")
                return slots(df[~df.index.duplicated()])
            except Exception as e:
                print(f"{sym} retry {type(e).__name__} {str(e)[:80]}", flush=True)
                time.sleep(15)
        return None

    names = sorted(set(UNIVERSE) | set(BUYERS))
    data = {}
    for i, t in enumerate(["SPY"] + names):
        s = half_hours(t)
        if s:
            data[t] = s
        if i % 20 == 0:
            print(f"bars {i}/{len(names) + 1} {t}", flush=True)
    spy = data.pop("SPY")
    sessions = sorted(d for d in spy if d < BOX)
    dev_end = sessions[int(len(sessions) * 0.75)]
    out, meta = [], dict(shares=len(data), first=str(sessions[0]), last=str(sessions[-1]), develop_to=str(dev_end))

    df, picks = same_time(data, sessions, detail=True)
    out.append(report("B2 same time tomorrow: last half hour, top tenth against bottom tenth", df, B2_COST, dev_end))

    if "@" in os.environ.get("SEC_CONTACT", ""):
        ciks = {v["ticker"].replace("-", "."): int(v["cik_str"]) for v in ed.get("https://www.sec.gov/files/company_tickers.json").json().values()}
        raw = [(t, ciks[t], acc, when) for t in BUYERS if t in ciks and t in data for acc, when in ed.filings(ciks[t])]
        step = max(1, len(raw) // 12)
        zone = ed.clock_of([(c, acc, w) for _, c, acc, w in raw[::step]][:12])
        sess = dict(list=sessions, set=set(sessions))
        react = {}
        for t, _, _, when in raw:
            x = datetime.fromisoformat(when.replace("Z", "")[:19])
            x = x.replace(tzinfo=UTC).astimezone(NY) if zone == "utc" else x.replace(tzinfo=NY)
            d = ed.reaction_day(x, sess)
            if d is not None:
                react.setdefault(t, set()).add(d)
        black = {t: blackout_days(r, sessions) for t, r in react.items()}
        buyers = {t: data[t] for t in react}
        meta["buyers"] = len(buyers)
        meta["blackout_share_of_days"] = round(float(np.mean([len(b) / len(sessions) for b in black.values()])), 3)
        out.append(report("B1 buyback windows: open-window days, 10:00 to 15:30, against SPY", buyback(buyers, spy, black, True), B1_COST, dev_end))
        out.append(report("B1 placebo, not counted: the same on blackout days", buyback(buyers, spy, black, False), B1_COST, dev_end, note="placebo"))
    else:
        meta["buyback"] = "not run: SEC_CONTACT is not set"
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "batch15.json").write_text(json.dumps(dict(meta=meta, results=out), indent=1))
    print(json.dumps(meta))
    for r in out:
        print(r["strategy"], "| gross", r["gross_bps"], "| dev", r["dev"], "| val", r["val"])


if __name__ == "__main__":
    main()
