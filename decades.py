"""Earlier decades: the daily rules that passed, run unchanged on years none of them has ever seen.

    python -u decades.py --out results

Our own data starts in 2016. Daily prices for SPY (from 1993), DIA (1998) and QQQ (1999) are published free, so the
rules that hold for days can be read on 1993 to 2015: up to 23 more years, with the dot-com fall and 2008 in them.
Declared in research/log.md before running. Same rules, same settings, one reading, not a new attempt. It cannot
turn a fail into a pass or a pass into a fail under rule 12; it says how much weight the pass will bear.
"Holds up" is the test rule 17 already uses: positive after costs with t above 1.65.

Prices are adjusted for dividends and splits, as our own are. Costs: 1 bp (today's) and 10 bp (nearer the 1990s,
when SPY was quoted in sixteenths of a dollar).
"""
import argparse
import json
import time
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from batch12 import stats
from batch22 import ibs_bounce, rsi_bounce

OURS_FROM = date(2016, 1, 4)
RULES = [("Spring: RSI(2) bounce, SPY", "SPY", lambda d: rsi_bounce(d)),
         ("Pogo: RSI(2) bounce, QQQ", "QQQ", lambda d: rsi_bounce(d)),
         ("Coil: bar strength below 0.10, QQQ", "QQQ", lambda d: ibs_bounce(d, 0.10)),
         ("Bar strength below 0.20, Dow (DIA)", "DIA", lambda d: ibs_bounce(d, 0.20)),
         ("Bar strength below 0.20, SPY (failed its lock-box)", "SPY", lambda d: ibs_bounce(d, 0.20)),
         # The same idea where no elf is planned: a reading of the idea, not a candidate.
         ("Reading only: RSI(2) bounce, Dow (DIA)", "DIA", lambda d: rsi_bounce(d)),
         ("Reading only: RSI(2) bounce, small companies (IWM)", "IWM", lambda d: rsi_bounce(d))]


def parse_yahoo(raw):
    """Daily open, high, low, close from Yahoo's chart reply, every price scaled by that day's adjusted close."""
    r = raw["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    adj = r["indicators"]["adjclose"][0]["adjclose"]
    days = [datetime.fromtimestamp(t, timezone.utc).date() for t in r["timestamp"]]
    d = pd.DataFrame(dict(open=q["open"], high=q["high"], low=q["low"], close=q["close"], adj=adj), index=days, dtype=float).dropna()
    d = d[(d["close"] > 0) & (d["high"] >= d["low"])]
    k = d["adj"] / d["close"]
    out = pd.DataFrame(dict(open=d["open"] * k, high=d["high"] * k, low=d["low"] * k, close=d["adj"]))
    return out[~out.index.duplicated()].sort_index()


def fetch(sym):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1=0&period2=9999999999&interval=1d&events=div%2Csplits"
    last = None
    for host in ("query1", "query2"):
        for n in range(3):
            try:
                req = urllib.request.Request(url.replace("query1", host), headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=60) as r:
                    return parse_yahoo(json.loads(r.read().decode()))
            except Exception as e:
                last = e
                print(f"{sym} {host} try {n + 1}: {type(e).__name__} {str(e)[:80]}", flush=True)
                time.sleep(10)
    raise SystemExit(f"no daily history for {sym}: {last}")


def read(d, rule, cost):
    """Stats for trades entered before our own data starts, and beside them the market's own rise."""
    tr = rule(d)
    old = tr[[x < OURS_FROM for x in tr.date]]
    net = old["ret"].astype(float) - cost
    cc = d["close"].pct_change().dropna()
    usual = float(cc[[x < OURS_FROM for x in cc.index]].mean())
    extra = net - old["held"] * usual
    by = {}
    for lo, hi in ((1993, 2000), (2000, 2003), (2003, 2008), (2008, 2010), (2010, 2016)):
        part = net[[lo <= x.year < hi for x in old.date]]
        if len(part) >= 5:
            by[f"{lo} to {hi - 1}"] = dict(n=int(len(part)), mean_bps=round(float(part.mean() * 1e4), 1))
    s = stats(net)
    return dict(s, first=str(old.date.min()) if len(old) else None, holds_up=bool(s["mean_bps"] > 0 and s["t"] > 1.65),
                worst_trade_pct=round(float(old["ret"].min() * 100), 1) if len(old) else None,
                longest_hold=int(old["held"].max()) if len(old) else None,
                above_market_bps=round(float(extra.mean() * 1e4), 1) if len(old) else None,
                above_market_t=round(float(extra.mean() / extra.std(ddof=1) * np.sqrt(len(extra))), 2) if len(old) > 5 else None,
                by_period=by)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="results")
    a = p.parse_args()
    data = {s: fetch(s) for s in sorted({s for _, s, _ in RULES})}
    out, L = {}, ["# Earlier decades", "",
                  "The daily rules, unchanged, on years before our own data starts (January 2016). One reading, not a new attempt. "
                  "Holds up = positive after costs with t above 1.65.", "",
                  "| Rule | From | Trades | Average a trade at 1 bp | t | Winners | At 10 bp | t | Above the market's own rise | Worst trade | Holds up |",
                  "|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, sym, rule in RULES:
        d = data[sym]
        a1, a10 = read(d, rule, 0.0001), read(d, rule, 0.0010)
        # the same source on our own years, to show the two data sets agree
        tr = rule(d)
        ours = tr[[OURS_FROM <= x < date(2025, 12, 29) for x in tr.date]]
        out[name] = dict(symbol=sym, at_1bp=a1, at_10bp=a10, same_source_2016_2025=stats(ours["ret"].astype(float) - 0.0001))
        L.append(f"| {name} | {a1['first']} | {a1['n']} | {a1['mean_bps']:+} bps | {a1['t']} | {a1['win']:.0%} | {a10['mean_bps']:+} | {a10['t']} | "
                 f"{a1['above_market_bps']:+} (t {a1['above_market_t']}) | {a1['worst_trade_pct']}% | {'yes' if a1['holds_up'] else 'no'} |")
        print(name, json.dumps(out[name], default=float), flush=True)
    L += ["", "## By period, at 1 bp", ""]
    for name, x in out.items():
        L.append(f"- **{name}**: " + "; ".join(f"{k}: {v['mean_bps']:+} bps ({v['n']})" for k, v in x["at_1bp"]["by_period"].items()))
    L += ["", "## Check on the data", "", "The same free source on 2016 to 2025, where our own data gave the develop and validate figures:", ""]
    L += [f"- {name}: {x['same_source_2016_2025']['mean_bps']:+} bps a trade, t {x['same_source_2016_2025']['t']}, "
          f"{x['same_source_2016_2025']['n']} trades" for name, x in out.items()]
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "decades.json").write_text(json.dumps(out, indent=1, default=float))
    (Path(a.out) / "decades.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
