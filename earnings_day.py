"""Eighth research batch: earnings-day momentum on S&P 500 shares. Declared in research/log.md on 31 December 2026.

Reason: earnings are the largest scheduled news a share gets. If large orders take all day to fill, a share that gaps
on its results should keep going. The other side is holders who take profit at the open.

Rule: the reaction day comes from the filing time of the 8-K with item 2.02 (filed before 09:30: that session; after
16:00: the next one; in between: skipped). If the share opens 2% or more away from the prior close, go with the gap at
the 09:35 open and leave at the 15:55 open. 6 bp round trip. Trades are averaged by day, so a busy day counts once.

Known bias: the universe is today's index list, so shares that later left the index are missing. That flatters longs.
The lock-box is never requested: data stops before 29 December 2025.

    python earnings_day.py --out results
"""
import argparse
import json
import os
import time
from datetime import datetime, time as clock, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

from research import LOCKBOX_START, stats

NY, UTC = ZoneInfo("America/New_York"), ZoneInfo("UTC")
START, GAP, COST = "2022-01-03", 0.02, 0.0006
# The SEC asks automated users to name a contact. It is a repository secret, because this repo is public.
AGENT = {"User-Agent": f"Day-Trade-Bot {os.environ.get('SEC_CONTACT', '')}".strip()}


def reaction_day(accepted, sessions):
    """First session that could react to a filing accepted at this New York time, or None if filed mid-session."""
    d, t = accepted.date(), accepted.time()
    if d in sessions["set"] and clock(9, 30) <= t < clock(16, 0):
        return None
    before_open = t < clock(9, 30)
    return next((s for s in sessions["list"] if s > d or (s == d and before_open)), None)


def day_trade(g, prev_close):
    """(gap, net return, side) from one day's 5-minute bars, or None if the gap is too small or bars are missing."""
    hhmm = {t.strftime("%H:%M"): i for i, t in enumerate(g.index)}
    if not {"09:30", "09:35", "15:55"} <= set(hhmm) or len(g) < 70:
        return None
    o = g["open"].values
    gap = o[hhmm["09:30"]] / prev_close - 1
    if abs(gap) < GAP:
        return None
    side = 1 if gap > 0 else -1
    return gap, side * (o[hhmm["15:55"]] / o[hhmm["09:35"]] - 1) - COST, side


def get(url, headers=None, tries=4):
    import requests
    for n in range(tries):
        r = requests.get(url, headers={**AGENT, **(headers or {})}, timeout=30)
        time.sleep(0.15)   # the SEC allows ten requests a second
        if r.status_code in (200, 206):
            return r
        time.sleep(3 * (n + 1))
    raise RuntimeError(f"HTTP {r.status_code} for {url}")


def filings(cik):
    """[(accession number, raw acceptance time)] for every 8-K with item 2.02 in the period."""
    top = get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json").json()["filings"]
    blocks = [top["recent"]] + [get(f"https://data.sec.gov/submissions/{f['name']}").json()
                                for f in top.get("files", []) if f["filingTo"] >= START]
    out = []
    for b in blocks:
        for form, items, acc, when in zip(b["form"], b["items"], b["accessionNumber"], b["acceptanceDateTime"]):
            if form == "8-K" and "2.02" in items.split(",") and START <= when[:10] < str(LOCKBOX_START):
                out.append((acc, when))
    return out


def clock_of(samples):
    """The SEC marks these times 'Z'. Check them against the filing's own header, which is in New York time."""
    votes = {"utc": 0, "ny": 0}
    for cik, acc, when in samples:
        head = get(f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{acc}.txt", {"Range": "bytes=0-3000"}).text
        stamp = head.split("<ACCEPTANCE-DATETIME>")[1][:14]
        raw = datetime.fromisoformat(when.replace("Z", "")[:19])
        true = datetime.strptime(stamp, "%Y%m%d%H%M%S")
        votes["utc"] += abs(raw.replace(tzinfo=UTC).astimezone(NY).replace(tzinfo=None) - true) < timedelta(minutes=2)
        votes["ny"] += abs(raw - true) < timedelta(minutes=2)
    winner = max(votes, key=votes.get)
    if votes[winner] < len(samples):
        raise SystemExit(f"Filing times could not be confirmed ({votes} of {len(samples)}). Test not run.")
    return winner


def main():
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="results")
    p.add_argument("--limit", type=int, default=0)
    a = p.parse_args()
    if "@" not in os.environ.get("SEC_CONTACT", ""):
        raise SystemExit("SEC_CONTACT is not set. Add it as a repository secret. Test not run.")
    client = StockHistoricalDataClient(os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"])

    def bars(symbols, frame, start, end):
        for n in range(4):
            try:
                time.sleep(0.35)
                df = client.get_stock_bars(StockBarsRequest(symbol_or_symbols=symbols, timeframe=frame, start=start, end=end,
                                                            feed=DataFeed.SIP, adjustment=Adjustment.SPLIT)).df
                return df
            except Exception as e:
                print(f"retry {type(e).__name__} {str(e)[:80]}", flush=True)
                time.sleep(10)
        raise RuntimeError("price download failed")

    tickers = [t.strip().replace("-", ".") for t in open("sip/universe.txt") if t.strip() and not t.startswith("#")]
    tickers = tickers[:a.limit] if a.limit else tickers
    ciks = {v["ticker"].replace("-", "."): int(v["cik_str"]) for v in get("https://www.sec.gov/files/company_tickers.json").json().values()}
    raw = [(t, ciks[t], acc, when) for t in tickers if t in ciks for acc, when in filings(ciks[t])]
    print(f"{len(raw)} results filings from {len({r[0] for r in raw})} of {len(tickers)} companies", flush=True)
    step = max(1, len(raw) // 12)
    zone = clock_of([(c, acc, w) for _, c, acc, w in raw[::step]][:12])
    print(f"filing times are in {zone}, confirmed on filing headers", flush=True)

    first, last = datetime(2021, 12, 20, tzinfo=NY), datetime(LOCKBOX_START.year, LOCKBOX_START.month, LOCKBOX_START.day, tzinfo=NY)
    spy = bars("SPY", TimeFrame.Day, first, last).droplevel(0)
    days = [x.tz_convert(NY).date() for x in spy.index]
    days = [d for d in days if d < LOCKBOX_START]
    sessions = dict(list=days, set=set(days))
    closes, opens = {}, {}
    names = sorted({r[0] for r in raw})
    for i in range(0, len(names), 25):
        for (sym, ts), row in bars(names[i:i + 25], TimeFrame.Day, first, last).iterrows():
            closes[sym, ts.tz_convert(NY).date()], opens[sym, ts.tz_convert(NY).date()] = row["close"], row["open"]

    events, midday = {}, 0
    for t, _, _, when in raw:
        x = datetime.fromisoformat(when.replace("Z", "")[:19])
        x = x.replace(tzinfo=UTC).astimezone(NY) if zone == "utc" else x.replace(tzinfo=NY)
        d = reaction_day(x, sessions)
        if d is None:
            midday += 1
            continue
        i = days.index(d)
        pc = closes.get((t, days[i - 1])) if i else None
        if pc and (t, d) in opens and abs(opens[t, d] / pc - 1) >= GAP * 0.75:   # rough screen; the exact test is on 5-minute bars
            events.setdefault(d, {})[t] = pc
    print(f"{sum(map(len, events.values()))} gap events on {len(events)} days; {midday} filings skipped (mid-session or no session)", flush=True)

    rows = []
    for d in sorted(events):
        start = datetime(d.year, d.month, d.day, 9, 30, tzinfo=NY)
        df = bars(sorted(events[d]), TimeFrame(5, TimeFrameUnit.Minute), start, start.replace(hour=15, minute=59))
        for sym in df.index.get_level_values(0).unique():
            g = df.loc[sym]
            g.index = g.index.tz_convert(NY)
            res = day_trade(g, events[d][sym])
            if res:
                rows.append((d, sym, *res))
    tr = pd.DataFrame(rows, columns=["date", "ticker", "gap", "ret", "side"])
    dev_end = datetime.fromisoformat(json.loads(Path("results/research.json").read_text())["meta"]["develop_to"]).date()

    def period(x):
        out = {}
        for name, part in (("dev", x[x.date < dev_end]), ("val", x[x.date >= dev_end])):
            out[name] = {**stats(part.groupby("date")["ret"].mean()), "trades": len(part),
                         "per_trade_bps": round(part.ret.mean() * 1e4, 2) if len(part) else 0.0}
        return out
    res = dict(rule="gap 2% or more on the reaction day, 09:35 to 15:55, 6 bp cost", develop_to=str(dev_end),
               companies=len(names), filings=len(raw), filing_clock=zone, first=str(tr.date.min()), last=str(tr.date.max()),
               all=period(tr), description_only=dict(longs=period(tr[tr.side == 1]), shorts=period(tr[tr.side == -1])))
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "earnings_day.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
