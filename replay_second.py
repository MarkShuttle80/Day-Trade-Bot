"""A second entry each day for the options desk, on real option prices since February 2024. Agreed by Mark on
31 December 2026 and declared in research/log.md before running.

    python replay_second.py --data data --out results

  4a. Penny (SPY) and Feather (QQQ): one sale at 10:00 New York (the baseline, tested before), one at 12:00, both.
  4b. A second breakout for Rusty (IWM) and Zip (SPY, QQQ, IWM). The first opening range breakout has failed when
      price trades back to the middle of the range. After that, take the next 5-minute close beyond the range on
      the right side of VWAP, entered before 12:00 New York. Only the extra trade is measured.
The lock-box (29 December 2025 onwards) is not read. Same prices, slippage cases and fees as replay_spreads.py.
"""
import argparse
import json
from pathlib import Path

import pandas as pd

import paper_bot as pb
import replay_spreads as rs
import spread_bot as sb
from engine import Config, find_signal, load_bars, walk_exit

BEFORE = "12:00"


def second_signal(day, cfg):
    """The next breakout after the first one has failed, in the same form as engine.find_signal, or None."""
    one = find_signal(day, cfg)
    if one is None:
        return None
    n = cfg.or_minutes // 5
    hi, lo, mid = day["high"].iloc[:n].max(), day["low"].iloc[:n].min(), one["stop"]
    h, l, c, o = (day[x].values for x in ("high", "low", "close", "open"))
    typical = (day["high"] + day["low"] + day["close"]) / 3
    vwap = ((typical * day["volume"]).cumsum() / day["volume"].cumsum()).values
    failed = next((i for i in range(one["entry_i"], len(day))
                   if (l[i] <= mid if one["direction"] == 1 else h[i] >= mid)), None)
    if failed is None:
        return None
    end = pd.Timestamp(f"{day.index[0].date()} {BEFORE}", tz=rs.NY)
    for i in range(failed + 1, len(day) - 1):
        if day.index[i + 1] >= end:
            return None
        side = 1 if c[i] > hi and c[i] > vwap[i] else -1 if c[i] < lo and c[i] < vwap[i] else 0
        if side:
            risk = side * (o[i + 1] - mid)
            if risk <= 0:
                return None
            return dict(direction=side, entry_i=i + 1, entry=o[i + 1], stop=mid, target=o[i + 1] + side * cfg.target_r * risk)
    return None


def long_option_day(sym, cfg, day, day_bars, data):
    """Zip's trade on the second breakout: one at-the-money same-day option, out on the share price's stop, target or 15:15."""
    if len(day_bars) < 70:
        return "short session"
    sig = second_signal(day_bars, cfg)
    if sig is None:
        return "no breakout"
    opt = pb.occ_symbol(sym, day, round(sig["entry"]), sig["direction"] == 1)
    exit_ts, _, reason = walk_exit(day_bars, sig, cfg)
    bars = data.day_bars([opt], day)
    if bars is None:
        return "data error"
    entry_ts = day_bars.index[sig["entry_i"]]
    paid, got = rs.price_at(bars.get(opt), entry_ts), rs.price_at(bars.get(opt), exit_ts)
    if paid is None or got is None or paid < 0.05:
        return "no option prices"
    out = dict(date=str(day), entry_time=f"{entry_ts:%H:%M}")
    for case, slip in rs.SLIPPAGE.items():
        out[case] = dict(reason=reason, pnl=round((max(got - slip, 0) - paid - slip) * 100 - 2 * pb.commission(cfg, 1), 2))
    return out


def summary(trades, split, days):
    out = {}
    for case in rs.SLIPPAGE:
        by_day = {}
        for x in trades:
            if x.get(case):
                by_day.setdefault(x["date"], []).append(x[case]["pnl"])
        dev = [sum(v) for d, v in sorted(by_day.items()) if d < str(split)]
        val = [sum(v) for d, v in sorted(by_day.items()) if d >= str(split)]
        a, b = rs.stats(dev), rs.stats(val)
        out[case] = dict(trades=sum(map(len, by_day.values())), develop=a, validate=b,
                         clears=bool(len(dev) >= 100 and a.get("t", 0) > 2.5 and b.get("avg_usd", -1) > 0))
    return dict(days=days, cases=out)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data")
    p.add_argument("--out", default="results")
    a = p.parse_args()
    cfg, data, results, skipped = Config(), rs.OptionData(), {}, {}

    def go(label, sym, one_day):
        bars = load_bars(Path(a.data) / f"{sym}.csv")
        days = [d for d in sorted(set(bars.index.date)) if rs.START <= d < rs.LOCKBOX_START]
        by_day = {d: g for d, g in bars.groupby(bars.index.date)}
        trades, skips = [], {}
        for d in days:
            r = one_day(d, by_day[d])
            if isinstance(r, str):
                skips[r] = skips.get(r, 0) + 1
                if r == "data error" and skips[r] >= 10 and not trades:
                    raise SystemExit(f"{label}: the data feed is refusing us: {data.errors}")
            else:
                trades.append(r)
        skipped[label] = skips
        print(label, len(trades), skips, flush=True)
        return trades, days[int(len(days) * 0.75)], len(days)

    for elf, bot in (("Penny SPY", "spread-put-spy"), ("Feather QQQ", "spread-condor-qqq")):
        v, legs = sb.VARIANTS[bot], {}
        for clock in ("10:00", "12:00"):
            legs[clock], split, n = go(f"{elf} {clock}", v["symbol"],
                                       lambda d, g: rs.replay_day(bot, v, cfg, d, g, data, clock=clock))
        results[f"{elf}, 10:00 only (baseline)"] = summary(legs["10:00"], split, n)
        results[f"{elf}, 12:00 only"] = summary(legs["12:00"], split, n)
        results[f"{elf}, both"] = summary(legs["10:00"] + legs["12:00"], split, n)
    v = sb.VARIANTS["spread-trend-iwm"]
    t, split, n = go("Rusty IWM second breakout", "IWM",
                     lambda d, g: rs.replay_day("spread-trend-iwm", v, cfg, d, g, data, signal=second_signal))
    results["Rusty IWM, second breakout"] = summary(t, split, n)
    for sym in ("SPY", "QQQ", "IWM"):
        t, split, n = go(f"Zip {sym} second breakout", sym, lambda d, g: long_option_day(sym, cfg, d, g, data))
        results[f"Zip {sym}, second breakout"] = summary(t, split, n)

    out = Path(a.out)
    out.mkdir(exist_ok=True)
    meta = dict(first_day=str(rs.START), lockbox_from=str(rs.LOCKBOX_START), api_calls=data.calls, errors=data.errors,
                skipped=skipped, slippage_per_leg=rs.SLIPPAGE)
    (out / "second_entry.json").write_text(json.dumps(dict(meta=meta, results=results), indent=1))
    lines = ["# A second entry each day for the options desk\n", "US dollars per contract a day, after commission.\n",
             "| Rule | Slippage | Trades | Develop days | Develop avg | Develop t | Validate days | Validate avg | Clears |",
             "|---|---|---|---|---|---|---|---|---|"]
    for k, r in results.items():
        for case, c in r["cases"].items():
            d, w = c["develop"], c["validate"]
            lines.append(f"| {k} | {case} | {c['trades']} | {d['n']} | {d.get('avg_usd')} | {d.get('t')} | {w['n']} | "
                         f"{w.get('avg_usd')} | {'yes' if c['clears'] else 'no'} |")
    (out / "second_entry.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
