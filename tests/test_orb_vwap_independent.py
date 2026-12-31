"""Second, separately written version of the opening range rule that cleared develop and validate on
31 December 2026. It is built a different way (15-minute candles by resampling, its own exit walk) and must
agree with batch9.orb_vwap trade for trade. Run: python tests/test_orb_vwap_independent.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch9 as b9
from test_batch9 import fine_walk_bars


def walk(day5, start, side, stop, target):
    """Exit price ratio for one half of the position. Stop first inside a bar, as in the declared verdict."""
    entry = day5["open"].iloc[start]
    for i in range(start, len(day5)):
        bar = day5.iloc[i]
        if bar.name.strftime("%H:%M") == "15:50":
            return side * (bar["open"] / entry - 1)
        if side == 1 and bar["low"] <= stop:
            return min(bar["open"], stop) / entry - 1
        if side == -1 and bar["high"] >= stop:
            return -(max(bar["open"], stop) / entry - 1)
        if side == 1 and bar["high"] >= target:
            return target / entry - 1
        if side == -1 and bar["low"] <= target:
            return -(target / entry - 1)
    raise AssertionError("ran off the day")


def second_opinion(bars):
    c15 = bars.resample("15min", label="left", closed="left").agg(
        dict(open="first", high="max", low="min", close="last", volume="sum")).dropna()
    usual = c15["volume"].rolling(20).mean().shift(1)
    out = {}
    for day, day5 in bars.groupby(bars.index.date):
        if len(day5) != 78:
            continue
        candles = c15[c15.index.date == day]
        rng_hi, rng_lo = candles["high"].iloc[0], candles["low"].iloc[0]
        mid = (rng_hi + rng_lo) / 2
        typical = (day5["high"] + day5["low"] + day5["close"]) / 3
        vwap = (typical * day5["volume"]).cumsum() / day5["volume"].cumsum()
        for ts, cndl in candles.iloc[1:].iterrows():
            end = ts + pd.Timedelta(minutes=10)            # last 5-minute bar of this candle
            if end.strftime("%H:%M") > "14:55":
                break
            v_now = vwap.loc[end]
            side = 1 if cndl["close"] > rng_hi and cndl["close"] > v_now else \
                -1 if cndl["close"] < rng_lo and cndl["close"] < v_now else 0
            if side == 0 or np.isnan(usual.loc[ts]) or cndl["volume"] < 1.25 * usual.loc[ts]:
                continue
            start = day5.index.get_loc(end) + 1
            entry = day5["open"].iloc[start]
            risk = side * (entry - mid)
            if risk > 0:
                out[day] = (walk(day5, start, side, mid, entry + side * 1.5 * risk)
                            + walk(day5, start, side, mid, entry + side * 2.5 * risk)) / 2
            break
    return out


def main():
    for seed in (4, 31):
        bars = fine_walk_bars(days=400, seed=seed)
        # give volume a busy open so the volume test does real work
        shape = np.tile(1.8 - np.abs(np.linspace(-1, 1, 78)) * -1.0, len(bars) // 78)
        bars["volume"] = (bars["volume"] * shape).astype(int)
        mine = b9.orb_vwap(bars).set_index("date")["ret"].astype(float).to_dict()
        theirs = second_opinion(bars)
        assert set(mine) == set(theirs), (seed, "different days traded", sorted(set(mine) ^ set(theirs))[:5])
        worst = max(abs(mine[d] - theirs[d]) for d in mine)
        assert worst < 1e-12, (seed, "returns differ", worst)
        print(f"seed {seed}: {len(mine)} trades, both versions agree on every day (largest gap {worst:.1e})")
    print("opening range with VWAP and volume: independent version agrees: pass")


if __name__ == "__main__":
    main()
