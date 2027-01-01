"""A seven-day desk? Bitcoin day-trend tests on hourly bars. Declared in research/log.md on 1 January 2027 before
running. Develop and validate only: bars from the lock-box (29 December 2025 onwards) are dropped before any rule.

Why test it: bitcoin trades every day, so an elf here would collect seven paper sessions a week, not five.
Reason for the rule: published work finds the early part of bitcoin's day predicts the late part, as it does for
share indices (Shen, Urquhart and Wang, Financial Review 2022). The other side is liquidity providers who lean
against the early move and are squeezed later.

Constraints that shape the rule: Alpaca does not allow bitcoin to be sold short, so every variant is long only.
Fees are 0.15% to make and 0.25% to take, so a round trip costs 0.30% to 0.50%. Both are reported; the test is
judged at 0.50%, which is what a market order pays.

Hourly bars are stamped with their START in UTC. A decision uses closes up to the bar before the entry bar and
fills at the entry bar's open.
  (1) Up 1% or more from 00:00 to 08:00 UTC: buy at 08:00, sell at 23:00 UTC.
  (2) Up 1.5% or more from 00:00 to 14:00 UTC: buy at 14:00, sell at 21:00 UTC (New York hours).
  (3) Rule 1 on Saturdays and Sundays only.

    python crypto_desk.py --data data --out results
"""
import argparse
import json
import math
from datetime import date
from pathlib import Path

import pandas as pd

LOCKBOX_START = date(2025, 12, 29)
TAKER, MAKER = 0.0050, 0.0030


def day_trend(btc, decide=8, leave=23, bar=0.01, weekend_only=False):
    """One row per UTC day traded: date, ret before costs, trades. `btc` is hourly, indexed by bar start in UTC."""
    rows = []
    for d, g in btc.groupby(btc.index.date):
        if len(g) != 24 or (weekend_only and d.weekday() < 5):
            continue
        o, c = g["open"].values, g["close"].values
        if c[decide - 1] / o[0] - 1 >= bar:
            rows.append((d, float(o[leave] / o[decide] - 1), 1))
    return pd.DataFrame(rows, columns=["date", "ret", "trades"])


def stats(r):
    r = pd.Series(r, dtype=float).dropna()
    n = len(r)
    if n < 5:
        return dict(n=n, mean_bps=0.0, win=0.0, t=0.0, total_pct=0.0)
    sd = r.std()
    return dict(n=n, mean_bps=round(float(r.mean()) * 1e4, 2), win=round(float((r > 0).mean()), 3),
                t=round(float(r.mean() / (sd / math.sqrt(n))), 2) if sd > 0 else 0.0, total_pct=round(float(r.sum()) * 100, 1))


def report(name, df, dev_end):
    out = dict(strategy=name, gross_bps=round(float(df["ret"].mean()) * 1e4, 2) if len(df) else 0.0, days=len(df))
    for label, cost in (("taker", TAKER), ("maker", MAKER)):
        net = df["ret"] - cost
        out[label] = dict(cost_bps=cost * 1e4, dev=stats(net[df.date < dev_end]), val=stats(net[df.date >= dev_end]))
    out["by_year_taker_bps"] = {int(y): round(float(v) * 1e4, 1)
                                for y, v in (df["ret"] - TAKER).groupby(df["date"].map(lambda x: x.year)).mean().items()}
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data")
    p.add_argument("--out", default="results")
    a = p.parse_args()
    btc = pd.read_csv(Path(a.data) / "BTCUSD_1h.csv")
    btc["timestamp"] = pd.to_datetime(btc["timestamp"], utc=True)
    btc = btc.set_index("timestamp").sort_index()
    btc = btc[btc.index.date < LOCKBOX_START]
    days = sorted(set(btc.index.date))
    full = sum(1 for _, g in btc.groupby(btc.index.date) if len(g) == 24)
    dev_end = days[int(len(days) * 0.75)]
    res = [report("Bitcoin day trend: up 1% by 08:00 UTC, hold to 23:00", day_trend(btc), dev_end),
           report("Bitcoin day trend, New York hours: up 1.5% by 14:00 UTC, hold to 21:00", day_trend(btc, 14, 21, 0.015), dev_end),
           report("Bitcoin day trend at weekends only", day_trend(btc, weekend_only=True), dev_end)]
    meta = dict(first=str(days[0]), last=str(days[-1]), days=len(days), full_days=full, develop_to=str(dev_end))
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "crypto_desk.json").write_text(json.dumps(dict(meta=meta, results=res), indent=1))
    print(json.dumps(meta))
    for r in res:
        print(r["strategy"], "| gross", r["gross_bps"], "| taker dev", r["taker"]["dev"], "val", r["taker"]["val"])


if __name__ == "__main__":
    main()
