"""Queue item 11, declared in research/log.md before running: sell options only when they are dear.

    python -u replay_dear.py --data data --out results

Penny (put spread on SPY) and Feather (condor on QQQ) exactly as built, replayed on real option prices since
February 2024, lock-box not read. For each day the same prices that set the entry credit also give the morning's
implied move: the at-the-money call plus put for that day's expiry, over the share price. That is what the options
market expects the fund to move by the close. The realised figure is the fund's average absolute move from 10:00 to
the close over the prior 20 sessions. Dear means implied above realised.
  (1) trade only when implied is above realised;  (2) only when it is at least 20% above.  Baseline: every day.
Reason: an option seller is paid only when options price in more movement than arrives.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

import paper_bot as pb
import replay_spreads as rs
import spread_bot as sb
from engine import Config, load_bars

BOTS = ("spread-put-spy", "spread-condor-qqq")
LEVELS = {"every day (baseline)": None, "dear: implied above realised": 1.0, "dear by 20%": 1.2}
LOOK = 20


class WithStraddle:
    """Asks for the day's at-the-money call and put in the same request as the spread's legs."""
    def __init__(self, inner):
        self.inner, self.extra, self.last = inner, [], {}

    def day_bars(self, symbols, day):
        self.last = self.inner.day_bars(list(symbols) + list(self.extra), day)
        return self.last


def realised_moves(bars, clock="10:00"):
    """{date: average absolute move from `clock` to the close over the prior LOOK sessions}. Today is not used."""
    rows = {}
    for d, g in bars.groupby(bars.index.date):
        before = g[g.index < pd.Timestamp(f"{d} {clock}", tz=rs.NY)]
        if len(g) >= 70 and len(before):
            rows[d] = abs(float(g["close"].iloc[-1]) / float(before["close"].iloc[-1]) - 1)
    s = pd.Series(rows).sort_index()
    return s.rolling(LOOK).mean().shift(1).dropna().to_dict()


def one_day(bot, v, cfg, day, g, data, usual, clock="10:00"):
    """(trade dict or reason, implied move over realised or None)."""
    ts = pd.Timestamp(f"{day} {clock}", tz=rs.NY)
    before = g[g.index < ts]
    if before.empty:
        return "no underlying", None
    spot = float(before["close"].iloc[-1])
    k = round(spot)
    call, put = pb.occ_symbol(v["symbol"], day, k, True), pb.occ_symbol(v["symbol"], day, k, False)
    data.extra = [call, put]
    r = rs.replay_day(bot, v, cfg, day, g, data, clock=clock)
    a, b = (rs.price_at(data.last.get(x), ts + pd.Timedelta(minutes=5)) for x in (call, put)) if data.last else (None, None)
    ratio = (a + b) / spot / usual[day] if a and b and usual.get(day) else None
    return r, ratio


def summarise(rows, split, level, case):
    """rows: [(date string, ratio, trade dict)]."""
    keep = [(d, t[case]["pnl"]) for d, ratio, t in rows if t.get(case) and (level is None or (ratio is not None and ratio >= level))]
    dev, val = [p for d, p in keep if d < split], [p for d, p in keep if d >= split]
    sd, sv = rs.stats(dev), rs.stats(val)
    clears = bool(sd.get("n", 0) >= 100 and sd.get("t", 0) > 2.5 and sv.get("avg_usd", -1) > 0)
    return dict(develop=sd, validate=sv, all=rs.stats(dev + val), clears_rule_12=clears)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data")
    p.add_argument("--out", default="results")
    p.add_argument("--max-days", type=int, default=0)
    a = p.parse_args()
    cfg, data = Config(), WithStraddle(rs.OptionData())
    out = {}
    for bot in BOTS:
        v = sb.VARIANTS[bot]
        bars = load_bars(Path(a.data) / f"{v['symbol']}.csv")
        bars = bars[bars.index.date < rs.LOCKBOX_START]
        usual = realised_moves(bars)
        days = [d for d in sorted(set(bars.index.date)) if d >= rs.START]
        if a.max_days:
            days = days[-a.max_days:]
        split = str(days[int(len(days) * 0.75)])
        by_day = {d: g for d, g in bars.groupby(bars.index.date)}
        rows, skips = [], {}
        for i, d in enumerate(days):
            r, ratio = one_day(bot, v, cfg, d, by_day[d], data, usual)
            if isinstance(r, str):
                skips[r] = skips.get(r, 0) + 1
                if r == "data error" and skips[r] >= 10 and not rows:
                    break
            else:
                rows.append((str(d), ratio, r))
            if i % 50 == 0:
                print(bot, i, len(days), flush=True)
        ratios = [x for _, x, _ in rows if x is not None]
        res = dict(days=len(days), develop_to=split, priced_days=len(rows), skipped=skips, with_ratio=len(ratios),
                   ratio_median=round(float(np.median(ratios)), 2) if ratios else None,
                   share_dear=round(float(np.mean([x >= 1 for x in ratios])), 2) if ratios else None, levels={})
        for name, level in LEVELS.items():
            res["levels"][name] = {case: summarise(rows, split, level, case) for case in rs.SLIPPAGE}
        out[bot] = res
        for name, x in res["levels"].items():
            print(bot, "|", name, "| base dev", x["base"]["develop"], "| val", x["base"]["validate"],
                  "| stress all", x["stress"]["all"], flush=True)
        print(bot, {k: res[k] for k in ("days", "priced_days", "with_ratio", "ratio_median", "share_dear", "skipped")}, flush=True)
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "dear.json").write_text(json.dumps(dict(api_calls=data.inner.calls, errors=data.inner.errors, bots=out), indent=1))


if __name__ == "__main__":
    main()
