"""Replays the three option-selling bots on REAL historical option prices from Alpaca.

    python replay_spreads.py --data data --out results

Uses the same rules as spread_bot.py: same strikes, same credit floor, same 50% target,
2x stop and 15:15 exit. Option prices are 5-minute trade bars (history starts February 2024).
There are no historical bid and ask quotes, so two slippage cases are reported.
The lock-box (29 December 2025 onwards) is not read.
"""
import argparse
import json
import math
import os
import time
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

import paper_bot as pb
import spread_bot as sb
from engine import Config, find_signal, load_bars

NY = "America/New_York"
START = date(2024, 2, 5)
LOCKBOX_START = date(2025, 12, 29)
SLIPPAGE = {"base": 0.01, "stress": 0.02}   # USD per share, per leg, each way
STALE_MIN = 30                              # a leg with no trade in this many minutes cannot be priced
# Second batch, declared on 30 December 2026 before it was run. Each line is one attempt per bot.
DESIGNS = {
    "as built": {},
    "hold to 15:15": {"tp": None, "stop": None},          # reason: targets and stops trade on noise and pay to exit early
    "closer 0.25%": {"otm": 0.0025},                      # reason: a bigger credit makes fixed costs a smaller share
    "closer and hold": {"otm": 0.0025, "tp": None, "stop": None},
}


class OptionData:
    def __init__(self):
        from alpaca.data.historical import OptionHistoricalDataClient
        self.client = OptionHistoricalDataClient(os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"])
        self.calls, self.errors = 0, []

    def day_bars(self, symbols, day):
        from alpaca.data.requests import OptionBarsRequest
        from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
        start = pd.Timestamp(f"{day} 09:30", tz=NY)
        req = OptionBarsRequest(symbol_or_symbols=list(symbols), timeframe=TimeFrame(5, TimeFrameUnit.Minute),
                                start=start.to_pydatetime(), end=(start + pd.Timedelta(hours=6, minutes=30)).to_pydatetime())
        for attempt in range(3):
            try:
                self.calls += 1
                df = self.client.get_option_bars(req).df
                time.sleep(0.32)  # stay under 200 calls a minute
                if df.empty:
                    return {}
                out = {}
                for sym, g in df.groupby(level=0):
                    s = g.droplevel(0)["close"]
                    s.index = s.index.tz_convert(NY)
                    out[sym] = s
                return out
            except Exception as e:
                if len(self.errors) < 5:
                    self.errors.append(f"{type(e).__name__}: {str(e)[:160]}")
                time.sleep(2 + 3 * attempt)
        return None


def price_at(series, ts):
    """Last traded price at or before ts, if recent enough."""
    if series is None or series.empty:
        return None
    s = series[series.index <= ts]
    if s.empty or (ts - s.index[-1]) > pd.Timedelta(minutes=STALE_MIN):
        return None
    return float(s.iloc[-1])


def spread_value(bars, legs, ts):
    v = 0.0
    for leg in legs:
        p = price_at(bars.get(leg["symbol"]), ts)
        if p is None:
            return None
        v += p if leg["action"] == "sell" else -p
    return v


def replay_day(bot, v, cfg, day, day_bars, data, tp=sb.TAKE_PROFIT, stop=sb.STOP_MULT, clock="10:00", signal=find_signal):
    """One day for one bot. Returns a dict (a trade), or a string reason for no trade."""
    if len(day_bars) < 70:
        return "short session"
    if v["entry"] == "clock":
        entry_ts = pd.Timestamp(f"{day} {clock}", tz=NY)
        before = day_bars[day_bars.index < entry_ts]
        if before.empty:
            return "no underlying"
        spot = float(before["close"].iloc[-1])
        sides = ["put", "call"] if v["kind"] == "condor" else ["put"]
    else:
        sig = signal(day_bars, cfg)
        if sig is None:
            return "no breakout"
        entry_ts, spot = day_bars.index[sig["entry_i"]], float(sig["entry"])
        sides = ["put"] if sig["direction"] == 1 else ["call"]
    legs, shorts = sb.build_legs(v["symbol"], day, spot, sides, v["width"], v["otm"])
    bars = data.day_bars([leg["symbol"] for leg in legs], day)
    if bars is None:
        return "data error"
    mid = spread_value(bars, legs, entry_ts + pd.Timedelta(minutes=5))  # first prices after the entry decision
    if mid is None:
        return "no option prices"
    out = dict(date=str(day), entry_time=f"{entry_ts:%H:%M}", legs=len(legs), mid_credit=round(mid, 3))
    flat = pd.Timestamp(f"{day} {cfg.flat_time}", tz=NY)
    steps = pd.date_range(entry_ts + pd.Timedelta(minutes=10), flat, freq="5min")
    for case, slip in SLIPPAGE.items():
        credit = mid - slip * len(legs)
        if credit < sb.MIN_CREDIT:
            out[case] = None
            continue
        reason, value = "time", None
        for ts in steps:
            val = spread_value(bars, legs, ts)
            if val is None:
                continue
            value = val
            if tp is not None and val <= credit * (1 - tp):
                reason = "target"
                break
            if stop is not None and val >= credit * stop:
                reason = "stop"
                break
        if value is None:
            out[case] = None
            continue
        debit = min(max(value, 0.0) + slip * len(legs), v["width"] + 0.10)
        fees = 2 * len(legs) * pb.commission(cfg, 1)
        out[case] = dict(credit=round(credit, 3), debit=round(debit, 3), reason=reason,
                         pnl=round((credit - debit) * 100 - fees, 2))
    return out


def stats(pnls):
    n = len(pnls)
    if n < 5:
        return dict(n=n)
    a = np.array(pnls)
    eq = np.cumsum(a)
    sd = a.std(ddof=1)
    return dict(n=n, win=round(float((a > 0).mean()), 3), avg_usd=round(float(a.mean()), 2),
                total_usd=round(float(a.sum()), 2), t=round(float(a.mean() / (sd / math.sqrt(n))), 2) if sd > 0 else 0.0,
                worst_usd=round(float(a.min()), 2), max_drawdown_usd=round(float((np.maximum.accumulate(eq) - eq).max()), 2))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data")
    p.add_argument("--out", default="results")
    p.add_argument("--max-days", type=int, default=0, help="for a quick check")
    a = p.parse_args()
    cfg, data = Config(), OptionData()
    results = {}
    for bot, base in sb.VARIANTS.items():
        bars = load_bars(Path(a.data) / f"{base['symbol']}.csv")
        days = [d for d in sorted(set(bars.index.date)) if START <= d < LOCKBOX_START]
        if a.max_days:
            days = days[-a.max_days:]
        split = days[int(len(days) * 0.75)]
        by_day = {d: g for d, g in bars.groupby(bars.index.date)}
        for design, change in DESIGNS.items():
            v = dict(base, otm=change.get("otm", base["otm"]))
            tp, stop = change.get("tp", sb.TAKE_PROFIT), change.get("stop", sb.STOP_MULT)
            trades, skips = [], {}
            for d in days:
                r = replay_day(bot, v, cfg, d, by_day[d], data, tp, stop)
                if isinstance(r, str):
                    skips[r] = skips.get(r, 0) + 1
                    if r == "data error" and skips[r] >= 10 and not trades:
                        break  # the data feed is refusing us; stop and report
                else:
                    trades.append(r)
            res = dict(days=len(days), develop_to=str(split), priced_days=len(trades), skipped=skips, cases={})
            for case in SLIPPAGE:
                t = [(x["date"], x[case]) for x in trades if x.get(case)]
                dev = [c["pnl"] for d, c in t if d < str(split)]
                val = [c["pnl"] for d, c in t if d >= str(split)]
                reasons = {}
                for _, c in t:
                    reasons[c["reason"]] = reasons.get(c["reason"], 0) + 1
                passed = bool(len(dev) >= 75 and stats(dev).get("t", 0) > 2 and stats(val).get("avg_usd", -1) > 0)
                res["cases"][case] = dict(all=stats(dev + val), develop=stats(dev), validate=stats(val), exits=reasons,
                                          small_credit_days=len(trades) - len(t), passes_first_two_tests=passed)
            res["avg_mid_credit"] = round(float(np.mean([x["mid_credit"] for x in trades])), 3) if trades else None
            results[f"{bot} | {design}"] = res
            print(bot, design, json.dumps({k: res[k] for k in ("days", "priced_days", "skipped")}), flush=True)

    out = Path(a.out)
    out.mkdir(exist_ok=True)
    meta = dict(run=datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"), first_day=str(START), lockbox_from=str(LOCKBOX_START),
                api_calls=data.calls, errors=data.errors, slippage_per_leg=SLIPPAGE)
    (out / "spread_replay.json").write_text(json.dumps(dict(meta=meta, bots=results), indent=1))
    lines = ["# Option-selling bots replayed on real option prices\n", json.dumps(meta) + "\n",
             "Per contract, after commission. Base case assumes 1 cent of slippage per leg each way, stress case 2 cents.\n",
             "| Bot and design | Case | Trades | Win rate | Avg USD | Total USD | t | Worst USD | Max drawdown USD | Develop avg | Validate avg | Pass |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for bot, r in results.items():
        for case, c in r["cases"].items():
            s = c["all"]
            lines.append(f"| {bot} | {case} | {s.get('n')} | {s.get('win')} | {s.get('avg_usd')} | {s.get('total_usd')} | {s.get('t')} | "
                         f"{s.get('worst_usd')} | {s.get('max_drawdown_usd')} | {c['develop'].get('avg_usd')} | {c['validate'].get('avg_usd')} | "
                         f"{'yes' if c['passes_first_two_tests'] else 'no'} |")
    (out / "spread_replay.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
