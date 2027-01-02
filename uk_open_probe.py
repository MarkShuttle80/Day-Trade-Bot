"""Is the London "open" in the free daily file a price you could trade? A check for batch 26, not a test.

Sixty days of 5-minute prices for the FTSE 250 and FTSE 100 funds (the most the free source keeps). For each day:
the first 5-minute bar's open against the price at 08:05, 08:15 and 08:30 London time, and the day's result measured
from each of those instead of from the open. If the gap rules only work from the very first print, they are an
artefact of a wide opening spread, not something an order sent at 08:00 would have earned.

    python -u uk_open_probe.py
"""
import json
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

LON = ZoneInfo("Europe/London")


def five_minute(sym):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=60d&interval=5m"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        x = json.loads(r.read().decode())["chart"]["result"][0]
    q = x["indicators"]["quote"][0]
    idx = [datetime.fromtimestamp(t, LON) for t in x["timestamp"]]
    return pd.DataFrame(dict(open=q["open"], high=q["high"], low=q["low"], close=q["close"], volume=q["volume"]), index=idx).dropna()


def main():
    for sym in ("MIDD.L", "ISF.L"):
        try:
            b = five_minute(sym)
        except Exception as e:
            print(sym, "no data:", type(e).__name__, str(e)[:100], flush=True)
            continue
        rows, prev = [], None
        for d, g in b.groupby(b.index.date):
            t = lambda hh, mm: g[g.index <= datetime(d.year, d.month, d.day, hh, mm, tzinfo=LON)]
            if len(g) < 60 or t(8, 5).empty:
                prev = float(g["close"].iloc[-1]) if len(g) else prev
                continue
            first, last = float(g["open"].iloc[0]), float(g["close"].iloc[-1])
            at = {k: float(t(8, m)["close"].iloc[-1]) for k, m in (("08:05", 5), ("08:15", 15), ("08:30", 30))}
            if prev:
                rows.append(dict(day=d, first_bar=f"{g.index[0]:%H:%M}", gap=first / prev - 1, first=first, last=last,
                                 first_bar_range=float(g["high"].iloc[0] / g["low"].iloc[0] - 1), **at))
            prev = last
        r = pd.DataFrame(rows)
        if r.empty:
            print(sym, "no usable days", flush=True)
            continue
        usual = r["gap"].abs().rolling(20).mean().shift(1)
        print(f"{sym}: {len(r)} days, first bar usually at {r.first_bar.mode().iloc[0]}; first bar's own range {r.first_bar_range.median() * 1e4:.0f} bps (median); "
              f"first print against 08:05: {((r['08:05'] / r['first'] - 1).abs().median()) * 1e4:.0f} bps apart (median)", flush=True)
        for name, pick in (("opens down by its usual gap", r["gap"] <= -usual), ("opens up by its usual gap", r["gap"] >= usual)):
            s = r[pick & usual.notna()]
            if len(s) < 3:
                print(f"  {name}: {len(s)} days, too few", flush=True)
                continue
            line = ", ".join(f"from {k} {np.mean(s['last'] / s[k] - 1) * 1e4:+.0f} bps" for k in ("first", "08:05", "08:15", "08:30"))
            print(f"  {name}: {len(s)} days; to the close {line}; in the first five minutes the price moved {np.mean(s['08:05'] / s['first'] - 1) * 1e4:+.0f} bps", flush=True)


if __name__ == "__main__":
    main()
