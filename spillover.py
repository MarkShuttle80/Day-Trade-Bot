"""Earnings spillover: when one company in an industry jumps on its results, do its rivals follow for the rest of
that day? Declared in research/log.md on 1 January 2027 before running. Develop and validate only: nothing from
the lock-box (29 December 2025 onwards) is downloaded.

Reason: results from one company are news about its rivals too, and investors are slower to carry it across than
to price the reporter itself (Hou, 2007, on slow information diffusion within industries; the wider literature on
earnings-announcement spillovers). The other side is rival-company holders who have not yet looked.

Rule:
  - Eleven industry groups of large US companies, fixed below before any result was seen.
  - A reporter's reaction day comes from the filing time of its 8-K with item 2.02, as in the eighth batch.
  - Event: the reporter opens 3% or more away from its prior close on that day.
  - Rivals are the other members of its group, leaving out any with a reaction day of their own within two sessions
    either side. If reporters in one group disagree on direction that day, the group is skipped.
  - Trade each rival in the reporter's direction from the 09:35 open to the 15:55 open. Each day's trades share the
    pot equally. 6 bp round trip.
  - (1) every event; (2) only the first event of each group in each calendar quarter, when the news is freshest.

Known bias: the groups are today's large companies.

    python -u spillover.py --out results
"""
import argparse
import json
import math
import os
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

import earnings_day as ed

GAP, COST, QUIET = 0.03, 0.0006, 2
GROUPS = {
    "chips": ["NVDA", "AMD", "INTC", "MU", "AVGO", "QCOM", "TXN", "AMAT", "LRCX"],
    "banks": ["JPM", "BAC", "C", "WFC", "GS", "MS"],
    "software and cloud": ["MSFT", "GOOGL", "AMZN", "ORCL", "CRM", "NOW", "ADBE"],
    "airlines": ["DAL", "UAL", "AAL", "LUV"],
    "retail": ["WMT", "TGT", "COST", "HD", "LOW"],
    "oil": ["XOM", "CVX", "COP", "OXY", "SLB"],
    "drugs": ["PFE", "MRK", "LLY", "ABBV", "BMY", "JNJ"],
    "payments": ["V", "MA", "AXP", "PYPL"],
    "cars": ["F", "GM", "TSLA"],
    "adverts": ["META", "SNAP", "PINS"],
    "screens": ["NFLX", "DIS", "ROKU"],
}


def events(reaction, gaps, sessions, groups=GROUPS, gap=GAP, quiet=QUIET):
    """[(date, group, side, [rivals])]. `reaction` is {ticker: set of its own reaction days}; `gaps` is
    {(ticker, date): open against prior close}; `sessions` is the ordered list of trading days."""
    pos = {d: i for i, d in enumerate(sessions)}
    out = []
    for name, members in groups.items():
        by_day = {}
        for t in members:
            for d in reaction.get(t, ()):
                g = gaps.get((t, d))
                if g is not None and abs(g) >= gap:
                    by_day.setdefault(d, []).append(1 if g > 0 else -1)
        for d, sides in sorted(by_day.items()):
            if len(set(sides)) != 1 or d not in pos:
                continue
            near = set(sessions[max(0, pos[d] - quiet):pos[d] + quiet + 1])
            rivals = [t for t in members if not (reaction.get(t, set()) & near)]
            if rivals:
                out.append((d, name, sides[0], rivals))
    return sorted(out)


def first_of_quarter(evts):
    seen, out = set(), []
    for d, name, side, rivals in evts:
        key = (name, d.year, (d.month - 1) // 3)
        if key not in seen:
            seen.add(key)
            out.append((d, name, side, rivals))
    return out


def rival_move(g, side):
    """The rival's return in the reporter's direction, 09:35 open to 15:55 open, or None if bars are missing."""
    hhmm = {t.strftime("%H:%M"): i for i, t in enumerate(g.index)}
    if not {"09:35", "15:55"} <= set(hhmm) or len(g) < 70:
        return None
    o = g["open"].values
    return float(side * (o[hhmm["15:55"]] / o[hhmm["09:35"]] - 1))


def stats(r):
    r = pd.Series(r, dtype=float).dropna()
    n = len(r)
    if n < 5:
        return dict(n=n, mean_bps=0.0, win=0.0, t=0.0, total_pct=0.0)
    sd = r.std()
    return dict(n=n, mean_bps=round(float(r.mean()) * 1e4, 2), win=round(float((r > 0).mean()), 3),
                t=round(float(r.mean() / (sd / math.sqrt(n))), 2) if sd > 0 else 0.0, total_pct=round(float(r.sum()) * 100, 1))


def summarise(trades, dev_end, label, cost=COST):
    """trades: DataFrame date, ticker, group, ret (before costs). One figure per day: that day's equal-weight average."""
    day = trades.groupby("date")["ret"].mean() - cost
    dev, val = day[day.index < dev_end], day[day.index >= dev_end]
    years = {int(y): round(float(v) * 1e4, 1) for y, v in day.groupby(day.index.map(lambda x: x.year)).mean().items()}
    return dict(strategy=label, cost_bps=cost * 1e4, dev=stats(dev), val=stats(val), trades=len(trades),
                gross_bps=round(float(trades["ret"].mean()) * 1e4, 2) if len(trades) else 0.0, by_year=years,
                by_group={g: round(float(x["ret"].mean()) * 1e4, 1) for g, x in trades.groupby("group")})


def main():
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="results")
    a = p.parse_args()
    if "@" not in os.environ.get("SEC_CONTACT", ""):
        raise SystemExit("SEC_CONTACT is not set. Test not run.")
    ed.START = "2016-01-04"
    NY, UTC, BOX = ed.NY, ed.UTC, ed.LOCKBOX_START
    client = StockHistoricalDataClient(os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"])

    def bars(symbols, frame, start, end):
        for n in range(4):
            try:
                time.sleep(0.35)
                return client.get_stock_bars(StockBarsRequest(symbol_or_symbols=symbols, timeframe=frame, start=start, end=end,
                                                              feed=DataFeed.SIP, adjustment=Adjustment.SPLIT)).df
            except Exception as e:
                print(f"retry {type(e).__name__} {str(e)[:80]}", flush=True)
                time.sleep(10)
        raise RuntimeError("price download failed")

    names = sorted({t for m in GROUPS.values() for t in m})
    ciks = {v["ticker"].replace("-", "."): int(v["cik_str"]) for v in ed.get("https://www.sec.gov/files/company_tickers.json").json().values()}
    raw = [(t, ciks[t], acc, when) for t in names if t in ciks for acc, when in ed.filings(ciks[t])]
    print(f"{len(raw)} results filings from {len({r[0] for r in raw})} of {len(names)} companies", flush=True)
    step = max(1, len(raw) // 12)
    zone = ed.clock_of([(c, acc, w) for _, c, acc, w in raw[::step]][:12])
    print(f"filing times are in {zone}", flush=True)

    first, last = datetime(2015, 12, 15, tzinfo=NY), datetime(BOX.year, BOX.month, BOX.day, tzinfo=NY)
    spy = bars("SPY", TimeFrame.Day, first, last).droplevel(0)
    days = [d for d in (x.tz_convert(NY).date() for x in spy.index) if d < BOX]
    sessions = dict(list=days, set=set(days))
    closes, opens = {}, {}
    for i in range(0, len(names), 20):
        for (sym, ts), row in bars(names[i:i + 20], TimeFrame.Day, first, last).iterrows():
            closes[sym, ts.tz_convert(NY).date()], opens[sym, ts.tz_convert(NY).date()] = row["close"], row["open"]
    reaction, gaps = {}, {}
    for t, _, _, when in raw:
        x = datetime.fromisoformat(when.replace("Z", "")[:19])
        x = x.replace(tzinfo=UTC).astimezone(NY) if zone == "utc" else x.replace(tzinfo=NY)
        d = ed.reaction_day(x, sessions)
        if d is None or d not in sessions["set"]:
            continue
        reaction.setdefault(t, set()).add(d)
        i = days.index(d)
        pc = closes.get((t, days[i - 1])) if i else None
        if pc and (t, d) in opens:
            gaps[t, d] = opens[t, d] / pc - 1
    evts = events(reaction, gaps, days)
    print(f"{len(evts)} events on {len({e[0] for e in evts})} days", flush=True)

    rows = []
    by_day = {}
    for d, name, side, rivals in evts:
        by_day.setdefault(d, []).append((name, side, rivals))
    for n, d in enumerate(sorted(by_day)):
        want = sorted({t for _, _, rv in by_day[d] for t in rv})
        start = datetime(d.year, d.month, d.day, 9, 30, tzinfo=NY)
        df = bars(want, TimeFrame(5, TimeFrameUnit.Minute), start, start.replace(hour=15, minute=59))
        have = set(df.index.get_level_values(0)) if len(df) else set()
        for name, side, rivals in by_day[d]:
            for t in rivals:
                if t in have:
                    g = df.loc[t]
                    g.index = g.index.tz_convert(NY)
                    mv = rival_move(g, side)
                    if mv is not None:
                        rows.append((d, t, name, mv))
        if n % 50 == 0:
            print(f"bars {n}/{len(by_day)} {d}", flush=True)
    tr = pd.DataFrame(rows, columns=["date", "ticker", "group", "ret"])
    dev_end = days[int(len(days) * 0.75)]
    firsts = {(d, name) for d, name, _, _ in first_of_quarter(evts)}
    res = [summarise(tr, dev_end, "Earnings spillover: every event"),
           summarise(tr[[(d, g) in firsts for d, g in zip(tr.date, tr.group)]], dev_end,
                     "Earnings spillover: first event of each group in each quarter")]
    meta = dict(companies=len(names), filings=len(raw), events=len(evts), event_days=len(by_day), filing_clock=zone,
                first=str(tr.date.min()) if len(tr) else None, last=str(tr.date.max()) if len(tr) else None, develop_to=str(dev_end))
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "spillover.json").write_text(json.dumps(dict(meta=meta, results=res), indent=1))
    print(json.dumps(meta))
    for r in res:
        print(r["strategy"], "dev", r["dev"], "val", r["val"], "gross", r["gross_bps"])


if __name__ == "__main__":
    main()
