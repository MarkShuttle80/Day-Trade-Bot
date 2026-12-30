"""Can Nimble's signal be traded with calls and puts? Replay on REAL option prices.

    python replay_noise_options.py --data data --out results

Takes the noise band bot's own entries and exits on QQQ (the strategy that passed) and prices three
ways of expressing each trade with options, declared on 30 December 2026 before running:

  spread 0DTE   buy the at-the-money option, sell the one USD 5 further out, same-day expiry
  single 0DTE   buy the at-the-money option outright, same-day expiry
  spread 1DTE   the same spread expiring the next trading day (less time decay), still closed the same day

Long signal = calls, short signal = puts. Same-day contracts must be closed by 15:25 New York time
(Alpaca stops same-day orders at 15:30), so no new same-day entry after 15:00.
Option prices are 5-minute trade bars from February 2024. The lock-box (29 December 2025 on) is not read.
"""
import argparse
import json
import time
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

import paper_bot as pb
from engine import Config, load_bars
from noise_bot import decide
from replay_spreads import LOCKBOX_START, NY, START, OptionData, price_at, stats

WIDTH = 5.0
SLIPPAGE = {"base": 0.01, "stress": 0.02}
DESIGNS = {"spread 0DTE": dict(dte=0, spread=True), "single 0DTE": dict(dte=0, spread=False),
           "spread 1DTE": dict(dte=1, spread=True)}


def nimble_trades(bars, lookback=14):
    """The noise band bot's trades: (day, direction, entry time, exit time, spot at entry)."""
    days = [(d, g) for d, g in bars.groupby(bars.index.date) if len(g) == 78]
    moves = np.array([np.abs(g["close"].values / g["open"].iloc[0] - 1) for _, g in days])
    out = []
    for i in range(lookback, len(days)):
        d, g = days[i]
        sigma = moves[i - lookback:i].mean(axis=0)
        o, pc = g["open"].iloc[0], days[i - 1][1]["close"].iloc[-1]
        close = g["close"].values
        typical = (g["high"] + g["low"] + g["close"]).values / 3
        vwap = np.cumsum(typical * g["volume"].values) / np.maximum(np.cumsum(g["volume"].values), 1)
        ub, lb = max(o, pc) * (1 + sigma), min(o, pc) * (1 - sigma)
        pos, entry = 0, None
        for k in range(5, 72, 6):   # 10:00 ... 15:30
            t = g.index[k] + pd.Timedelta(minutes=5)
            new = decide(pos, close[k], ub[k], lb[k], vwap[k])
            if new != pos:
                if pos != 0:
                    out.append((d, pos, entry[0], t, entry[1]))
                entry = (t, close[k]) if new != 0 else None
                pos = new
        if pos != 0:
            out.append((d, pos, entry[0], g.index[-1] + pd.Timedelta(minutes=5), entry[1]))
    return out, [d for d, _ in days]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data")
    p.add_argument("--out", default="results")
    p.add_argument("--pause", type=float, default=1.0, help="seconds between data calls; keep high while bots trade")
    a = p.parse_args()
    cfg, data = Config(), OptionData()
    bars = load_bars(Path(a.data) / "QQQ.csv")
    trades, all_days = nimble_trades(bars)
    trades = [t for t in trades if START <= t[0] < LOCKBOX_START]
    days = sorted({t[0] for t in trades})
    split = days[int(len(days) * 0.75)]
    next_day = {d: all_days[i + 1] for i, d in enumerate(all_days[:-1])}
    rows = {k: [] for k in DESIGNS}
    skipped = {k: {} for k in DESIGNS}

    for day, direction, t_in, t_out, spot in trades:
        call = direction == 1
        atm = float(round(spot))
        far = atm + WIDTH if call else atm - WIDTH
        legs = {}
        for dte in (0, 1):
            exp = day if dte == 0 else next_day.get(day)
            if exp is None:
                continue
            legs[dte] = (pb.occ_symbol("QQQ", exp, atm, call), pb.occ_symbol("QQQ", exp, far, call))
        got = data.day_bars([s for pair in legs.values() for s in pair], day)
        time.sleep(a.pause)
        if got is None:
            continue
        for name, dsg in DESIGNS.items():
            if dsg["dte"] not in legs:
                continue
            long_s, short_s = legs[dsg["dte"]]
            cutoff_in = pd.Timestamp(f"{day} 15:00", tz=NY)
            cutoff_out = pd.Timestamp(f"{day} 15:25", tz=NY)
            if dsg["dte"] == 0 and t_in > cutoff_in:
                skipped[name]["too late for same-day"] = skipped[name].get("too late for same-day", 0) + 1
                continue
            t_exit = min(t_out, cutoff_out) if dsg["dte"] == 0 else min(t_out, pd.Timestamp(f"{day} 15:50", tz=NY))
            n_legs = 2 if dsg["spread"] else 1

            def value(ts):
                v = price_at(got.get(long_s), ts)
                if v is None:
                    return None
                if dsg["spread"]:
                    s = price_at(got.get(short_s), ts)
                    if s is None:
                        return None
                    v -= s
                return v
            v_in, v_out = value(t_in + pd.Timedelta(minutes=5)), value(t_exit + pd.Timedelta(minutes=5))
            if v_in is None or v_out is None or v_in <= 0.05:
                skipped[name]["no option prices"] = skipped[name].get("no option prices", 0) + 1
                continue
            fees = 2 * n_legs * pb.commission(cfg, 1)
            rec = dict(date=str(day), debit=round(v_in, 2))
            for case, slip in SLIPPAGE.items():
                rec[case] = round((max(v_out - slip * n_legs, 0.0) - (v_in + slip * n_legs)) * 100 - fees, 2)
            rows[name].append(rec)

    res = {}
    for name, r in rows.items():
        df = pd.DataFrame(r)
        block = dict(trades=len(df), skipped=skipped[name], avg_debit_usd=round(float(df.debit.mean() * 100), 0) if len(df) else None, cases={})
        for case in SLIPPAGE:
            daily = df.groupby("date")[case].sum() if len(df) else pd.Series(dtype=float)
            dev, val = daily[daily.index < str(split)], daily[daily.index >= str(split)]
            sd, sv = stats(list(dev)), stats(list(val))
            block["cases"][case] = dict(all=stats(list(daily)), develop=sd, validate=sv,
                                        passes_first_two_tests=bool(sd.get("n", 0) >= 75 and sd.get("t", 0) > 2.5 and sv.get("avg_usd", -1) > 0))
        res[name] = block
    meta = dict(signal_trades=len(trades), days=len(days), develop_to=str(split), first=str(days[0]), last=str(days[-1]),
                api_calls=data.calls, errors=data.errors)
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "noise_options.json").write_text(json.dumps(dict(meta=meta, designs=res), indent=1))
    print(json.dumps(meta))
    for name, b in res.items():
        for case, c in b["cases"].items():
            print(name, case, "debit", b["avg_debit_usd"], "all", c["all"], "| dev", c["develop"].get("avg_usd"), c["develop"].get("t"),
                  "| val", c["validate"].get("avg_usd"), "| pass", c["passes_first_two_tests"])


if __name__ == "__main__":
    main()
