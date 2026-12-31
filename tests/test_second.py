"""Checks the second-entry replay on made-up data. Run: python tests/test_second.py"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import paper_bot as pb
import replay_second as r2
import replay_spreads as rs
import spread_bot as sb
from engine import Config, bs_price, find_signal, synthetic_bars


class Fake:
    """Option prices from a fair model on the same share prices, so a correct replay loses only its costs."""
    def __init__(self, bars):
        self.by_day, self.asked = {d: g for d, g in bars.groupby(bars.index.date)}, []

    def day_bars(self, symbols, day):
        out, g = {}, self.by_day[day]
        for s in symbols:
            _, call, k = pb.parse_occ(s)
            ends = g.index + pd.Timedelta(minutes=5)
            close = pd.Timestamp(f"{day} 16:00", tz=rs.NY)
            left = [(close - e).total_seconds() / 60 / (252 * 390) for e in ends]
            out[s] = pd.Series([bs_price(p, k, t, 0.19, 0.0, call) for p, t in zip(g["close"], left)], index=g.index)
            self.asked.append(s)
        return out


def main():
    cfg, bars = Config(), synthetic_bars(days=400, seed=9)
    data, n = Fake(bars), 0
    zips, noon = [], []
    for d, g in data.by_day.items():
        two = r2.second_signal(g, cfg)
        if two:
            n += 1
            one, i = find_signal(g, cfg), two["entry_i"]
            assert i > one["entry_i"] + 1 and f"{g.index[i]:%H:%M}" < "12:00"
            between = g.iloc[one["entry_i"]:i - 1]
            assert (between["low"].min() <= one["stop"]) if one["direction"] == 1 else (between["high"].max() >= one["stop"])
            cut = r2.second_signal(pd.concat([g.iloc[:i], g.iloc[i:] .assign(high=1e6, low=0.01, close=1.0)]), cfg)
            assert cut and cut["entry_i"] == i and cut["direction"] == two["direction"], "later bars change the signal"
        x = r2.long_option_day("SPY", cfg, d, g, data)
        zips += [x] if isinstance(x, dict) else []
        y = rs.replay_day("spread-put-spy", sb.VARIANTS["spread-put-spy"], cfg, d, g, data, clock="12:00")
        if isinstance(y, dict):
            assert y["entry_time"] == "12:00"
            noon.append(y)
    s = r2.summary(zips, sorted(data.by_day)[300], 400)["cases"]
    assert n > 40 and len(zips) == n and s["stress"]["develop"]["avg_usd"] < s["base"]["develop"]["avg_usd"]
    both = r2.summary(noon + noon, sorted(data.by_day)[300], 400)["cases"]["base"]
    single = r2.summary(noon, sorted(data.by_day)[300], 400)["cases"]["base"]
    assert both["develop"]["n"] == single["develop"]["n"] and abs(both["develop"]["avg_usd"] - 2 * single["develop"]["avg_usd"]) < 0.02
    print(f"OK: {n} second breakouts, all after the first failed and before 12:00; no look-ahead; averages",
          s["base"]["develop"], single["develop"])


if __name__ == "__main__":
    main()
