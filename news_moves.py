"""P4, news or no news: does a big morning move continue when there is news behind it, and reverse when there is not?
Declared in research/log.md on 1 January 2027 before running. Develop and validate only: nothing from the lock-box
(29 December 2025 onwards) is downloaded.

Reason: a move on information continues because investors take time to absorb it; a move with no news is somebody
who had to trade, and it is given back (Boudoukh, Feldman, Kogan and Richardson, NBER 18725; Jiang, Li and Wang,
"News Momentum").

Rule, on 15-minute bars of about 100 large US shares since 2016:
  - At 10:00 New York a share is a candidate if it has moved 2% or more from the prior session's close.
  - Headlines are Alpaca's (Benzinga) for that share, stamped after the prior close (16:00) and up to 09:30 that day.
    Only the time a headline was first published counts. Nothing stamped after 09:30 is read, so a "why is it
    moving" piece written about the move itself cannot label it.
  - NEWS: one or more headlines that name three shares or fewer. NO NEWS: no headline naming the share at all.
    A share named only in round-ups of four or more shares is left out as unclear.
  - Earnings were tested in the eighth batch: any candidate with a results-worded headline is left out entirely.
  - Trade from the 10:00 open to the 15:45 open. (1) fade the no-news moves; (2) follow the news moves; (3) both.
    Each day's trades share the pot equally. 6 bp round trip.

Known bias: the share list is today's large companies, so failures that left the market are missing.

    python -u news_moves.py --out results
"""
import argparse
import json
import math
import os
import re
import time as clock
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

NY = ZoneInfo("America/New_York")
LOCKBOX_START = date(2025, 12, 29)
START = "2016-01-04"
MOVE, COST, MAX_NAMED = 0.02, 0.0006, 3
RESULTS = re.compile(r"\b(q[1-4]|earnings|eps|results|revenue|guidance|quarter|quarterly|fiscal|fy\d{2,4})\b", re.I)
UNIVERSE = ("AAPL MSFT NVDA AMZN GOOGL META TSLA AVGO JPM V MA UNH XOM JNJ PG HD COST ABBV MRK CVX KO PEP WMT BAC ADBE "
            "CRM NFLX AMD TMO ACN LIN MCD CSCO ABT DHR WFC DIS TXN INTC QCOM VZ CMCSA PM NKE ORCL UPS IBM AMGN CAT GS HON "
            "BA SBUX LOW MS GE BLK RTX AXP SPGI DE MDT ISRG GILD BKNG LMT T C SCHW MDLZ ADP TJX CVS MMM MO PFE LLY BMY "
            "F GM PYPL UBER MU AMAT LRCX NOW SQ SHOP COIN PLTR SNAP ROKU ZM DKNG MRNA BABA NIO RIVN SOFI MARA AAL UAL CCL "
            "DAL FCX OXY SLB DVN X CLF").split()


# ------------------------------------------------------------------ pure parts (tested on made-up data)

def candidates(sym, bars, move=MOVE):
    """One row per day the share had moved `move` or more by 10:00. `bars` are 15-minute regular-session bars indexed
    by New York time. Uses only the prior close and the bar that closes at 10:00 to decide."""
    rows, prev_close, prev_day = [], None, None
    for d, g in bars.groupby(bars.index.date):
        t = {x.strftime("%H:%M"): i for i, x in enumerate(g.index)}
        full = len(g) == 26 and {"09:30", "09:45", "10:00", "15:45"} <= set(t)
        if full and prev_close:
            mv = g["close"].values[t["09:45"]] / prev_close - 1
            if abs(mv) >= move:
                o = g["open"].values
                side = 1 if mv > 0 else -1
                rows.append(dict(symbol=sym, date=d, prev_day=prev_day, move=float(mv), side=side,
                                 follow=float(side * (o[t["15:45"]] / o[t["10:00"]] - 1))))
        if full:
            prev_close, prev_day = g["close"].values[-1], d
    return rows


def label(cand, articles):
    """'news', 'none', 'unclear' or 'results' for one candidate. `articles` are dicts with created (aware datetime),
    symbols (list) and headline, already limited to this share. Only the window from the prior close to 09:30 counts."""
    lo = datetime.combine(cand["prev_day"], time(16, 0), NY)
    hi = datetime.combine(cand["date"], time(9, 30), NY)
    inside = [a for a in articles if lo < a["created"] <= hi]
    if any(RESULTS.search(a["headline"] or "") for a in inside):
        return "results"
    if not inside:
        return "none"
    return "news" if any(len(a["symbols"]) <= MAX_NAMED for a in inside) else "unclear"


def daily(cands, labels, arm):
    """One row per day: the equal-weight return of that day's trades in the arm, before costs."""
    per = {}
    for c, lab in zip(cands, labels):
        if lab == "news" and arm in ("follow news", "both"):
            per.setdefault(c["date"], []).append(c["follow"])
        if lab == "none" and arm in ("fade no news", "both"):
            per.setdefault(c["date"], []).append(-c["follow"])
    return pd.DataFrame([(d, float(np.mean(v)), 1, len(v)) for d, v in sorted(per.items())],
                        columns=["date", "ret", "trades", "names"])


def stats(r):
    r = pd.Series(r, dtype=float).dropna()
    n = len(r)
    if n < 5:
        return dict(n=n, mean_bps=0.0, win=0.0, t=0.0, total_pct=0.0)
    sd = r.std()
    return dict(n=n, mean_bps=round(r.mean() * 1e4, 2), win=round(float((r > 0).mean()), 3),
                t=round(r.mean() / (sd / math.sqrt(n)), 2) if sd > 0 else 0.0, total_pct=round(r.sum() * 100, 1))


def summarise(cands, labels, dev_end, cost=COST):
    out = []
    for arm in ("fade no news", "follow news", "both"):
        df = daily(cands, labels, arm)
        net = df.assign(ret=df["ret"] - cost)
        dev, val = net[net.date < dev_end], net[net.date >= dev_end]
        years = {int(y): round(float(g["ret"].mean()) * 1e4, 1) for y, g in net.groupby(net["date"].map(lambda x: x.year).astype(int))}
        out.append(dict(strategy=f"P4 {arm}", cost_bps=cost * 1e4, dev=stats(dev["ret"]), val=stats(val["ret"]),
                        gross_bps=round(float(df["ret"].mean()) * 1e4, 2) if len(df) else 0.0,
                        trades_dev=int(dev["names"].sum()), trades_val=int(val["names"].sum()), by_year=years))
    return out


# ------------------------------------------------------------------ downloads

def fetch_bars(client, sym):
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
    req = StockBarsRequest(symbol_or_symbols=sym, timeframe=TimeFrame(15, TimeFrameUnit.Minute),
                           start=datetime.fromisoformat(START).replace(tzinfo=NY),
                           end=datetime.combine(LOCKBOX_START, time(0, 0), NY) - timedelta(minutes=1),
                           feed=DataFeed.SIP, adjustment=Adjustment.SPLIT)
    df = client.get_stock_bars(req).df
    if df is None or not len(df):
        return None
    df = df.droplevel(0)
    df.index = df.index.tz_convert(NY)
    df = df[["open", "high", "low", "close", "volume"]].astype(float).between_time("09:30", "15:45")
    return df[~df.index.duplicated()]


def fetch_news(client, symbols, lo, hi):
    """Raw articles naming any of `symbols`, first published between lo and hi."""
    from alpaca.data.requests import NewsRequest
    for attempt in range(4):
        try:
            raw = client.get_news(NewsRequest(symbols=",".join(symbols), start=lo, end=hi, include_content=False,
                                              exclude_contentless=False, sort="asc"))
            items = raw.get("news", raw) if isinstance(raw, dict) else raw
            if isinstance(items, dict):          # some versions key the list differently
                items = next((v for v in items.values() if isinstance(v, list)), [])
            out = []
            for a in items:
                created = pd.Timestamp(a["created_at"]).tz_convert(NY).to_pydatetime()
                out.append(dict(created=created, symbols=list(a.get("symbols") or []), headline=a.get("headline") or ""))
            return out
        except Exception as e:      # rate limit or a passing fault: wait and try again
            print(f"news fault ({attempt + 1}): {str(e)[:120]}", flush=True)
            clock.sleep(20 * (attempt + 1))
    return None


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="results")
    p.add_argument("--limit", type=int, default=0, help="only the first N shares, for a quick check")
    a = p.parse_args()
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.historical.news import NewsClient
    key, sec = os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"]
    stocks, news = StockHistoricalDataClient(key, sec), NewsClient(key, sec, raw_data=True)
    names = UNIVERSE[:a.limit] if a.limit else UNIVERSE
    cands, have, all_days = [], [], set()
    for i, sym in enumerate(names):
        try:
            bars = fetch_bars(stocks, sym)
        except Exception as e:
            print(f"{sym}: bars failed: {str(e)[:100]}", flush=True)
            continue
        if bars is None:
            continue
        bars = bars[bars.index.date < LOCKBOX_START]
        got = candidates(sym, bars)
        cands += got
        have.append(sym)
        all_days |= set(bars.index.date)
        print(f"{i + 1}/{len(names)} {sym}: {len(set(bars.index.date))} days, {len(got)} candidates", flush=True)
    days = sorted(all_days)
    dev_end = days[int(len(days) * 0.75)]
    cands.sort(key=lambda c: (c["date"], c["symbol"]))
    by_day = {}
    for c in cands:
        by_day.setdefault((c["prev_day"], c["date"]), []).append(c)
    labels, failed, stamp_check = {}, 0, []
    for n, ((prev_day, d), group) in enumerate(sorted(by_day.items())):
        lo, hi = datetime.combine(prev_day, time(16, 0), NY), datetime.combine(d, time(9, 30), NY)
        arts = fetch_news(news, sorted({c["symbol"] for c in group}), lo, hi)
        clock.sleep(0.35)                                   # stay well inside 200 calls a minute
        if arts is None:
            failed += len(group)
            continue
        for c in group:
            mine = [x for x in arts if c["symbol"] in x["symbols"]]
            labels[(c["symbol"], c["date"])] = label(c, mine)
        if len(stamp_check) < 12 and arts:
            stamp_check.append(dict(day=str(d), first=str(arts[0]["created"]), headline=arts[0]["headline"][:80]))
        if n % 100 == 0:
            print(f"news {n}/{len(by_day)} {d}", flush=True)
    kept = [c for c in cands if (c["symbol"], c["date"]) in labels]
    labs = [labels[(c["symbol"], c["date"])] for c in kept]
    counts = {k: labs.count(k) for k in ("news", "none", "unclear", "results")}
    by_year = {}
    for c, lab in zip(kept, labs):
        by_year.setdefault(c["date"].year, {}).setdefault(lab, 0)
        by_year[c["date"].year][lab] += 1
    res = summarise(kept, labs, dev_end)
    meta = dict(shares=len(have), first=str(days[0]), last=str(days[-1]), develop_to=str(dev_end), candidates=len(cands),
                labelled=counts, labels_by_year=by_year, news_calls_failed=failed, sample_stamps=stamp_check)
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "news_moves.json").write_text(json.dumps(dict(meta=meta, results=res), indent=1, default=str))
    print(json.dumps(meta, default=str))
    for r in res:
        print(r["strategy"], "dev", r["dev"], "val", r["val"])


if __name__ == "__main__":
    main()
