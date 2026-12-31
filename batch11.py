"""Eleventh research batch: forced flows, session ranges and a few ideas from reels Mark sent. Declared in
research/log.md on 31 December 2026 before running. Develop and validate only.

Common rules: 5-minute bars, full 78-bar days only, a signal is read at a bar's close and filled at the next
bar's open, the stop counts first when one bar touches both stop and target, a gap through a stop fills at the
worse open, flat at 15:50 unless stated. Called from research.py, which removes the lock-box first. Each function
returns one row per day traded: date, ret (before costs, on the whole pot), trades.

Bar k opens at 09:30 plus 5k minutes, so bar 1 opens at 09:35, bar 72 at 15:30 and bar 76 at 15:50.
"""
from functools import lru_cache

import numpy as np
import pandas as pd
from pandas.tseries.holiday import (AbstractHolidayCalendar, GoodFriday, Holiday, USLaborDay, USMartinLutherKingJr,
                                    USMemorialDay, USPresidentsDay, USThanksgivingDay, nearest_workday, sunday_to_monday)

from batch7 import FLAT, _cols, _days, _frame, bracket, session_vwap
from batch10 import qualifying

LAST_SIGNAL = 65     # the bar that closes at 15:00
BASKET = ("AMD", "NFLX", "INTC", "BA", "DIS", "BAC", "F", "BABA", "MU", "COIN")


# ------------------------------------------------------------------ calendar

class _NYSE(AbstractHolidayCalendar):
    rules = [Holiday("New Year", month=1, day=1, observance=sunday_to_monday), USMartinLutherKingJr, USPresidentsDay,
             GoodFriday, USMemorialDay,
             Holiday("Juneteenth", month=6, day=19, start_date="2022-01-01", observance=nearest_workday),
             Holiday("Independence", month=7, day=4, observance=nearest_workday), USLaborDay, USThanksgivingDay,
             Holiday("Christmas", month=12, day=25, observance=nearest_workday)]


@lru_cache
def month_sessions(year, month):
    """The month's trading days from the published holiday calendar, never from the data, so the last days of a
    month are known in advance and a data set that stops part way through a month cannot shift them."""
    start = pd.Timestamp(year, month, 1)
    end = start + pd.offsets.MonthEnd(0)
    off = set(_NYSE().holidays(start, end))
    return [d.date() for d in pd.bdate_range(start, end) if d not in off]


# ------------------------------------------------------------------ forced flows

def month_end_rebalance(shares, bonds, gap=0.02):
    """Last four sessions of the month. If shares and Treasuries differ by more than 2 points for the month to the
    prior close, short the stronger and buy the weaker, half the pot each, 09:35 to 15:50."""
    ca = shares["close"].groupby(shares.index.date).last()
    cb = bonds["close"].groupby(bonds.index.date).last()
    closes = pd.concat([ca, cb], axis=1, keys=["a", "b"]).dropna()
    da, db = dict(_days(shares)), dict(_days(bonds))
    rows = []
    for d in sorted(set(da) & set(db)):
        if d not in month_sessions(d.year, d.month)[-4:]:
            continue
        first = d.replace(day=1)
        base, before = closes[closes.index < first], closes[(closes.index >= first) & (closes.index < d)]
        if base.empty or before.empty:
            continue
        mtd = before.iloc[-1] / base.iloc[-1] - 1
        diff = mtd["a"] - mtd["b"]
        if abs(diff) <= gap:
            continue
        oa, ob = da[d]["open"].values, db[d]["open"].values
        ra, rb = oa[FLAT] / oa[1] - 1, ob[FLAT] / ob[1] - 1
        rows.append((d, (-1 if diff > 0 else 1) * 0.5 * (ra - rb), 1))    # 1 bp a leg on half the pot each = 1 bp
    return _frame(rows)


def turn_of_month(bars, others=False):
    """Long from the open to the close on the last session of a month and the first three of the next.
    others=True returns every other day instead, for comparison only."""
    rows = []
    for d, g in _days(bars):
        s = month_sessions(d.year, d.month)
        if (d == s[-1] or d in s[:3]) != others:
            rows.append((d, g["close"].iloc[-1] / g["open"].iloc[0] - 1, 1))
    return _frame(rows)


def closing_pressure(bars, push=0.003):
    """If yesterday's last half hour moved 0.3% or more the same way as yesterday had gone by 15:30, take the
    other side today, 09:35 to 15:50. Yesterday must be the session directly before and a full one."""
    days, full = [(d, g) for d, g in bars.groupby(bars.index.date)], {d for d, _ in _days(bars)}
    rows = []
    for (_, pp), (pd_, p), (d, g) in zip(days, days[1:], days[2:]):
        if pd_ not in full or d not in full:
            continue
        o, c = p["open"].values, p["close"].values
        late, day = c[-1] / o[72] - 1, o[72] / pp["close"].iloc[-1] - 1
        if abs(late) >= push and late * day > 0:
            x = g["open"].values
            rows.append((d, (-1 if late > 0 else 1) * (x[FLAT] / x[1] - 1), 1))
    return _frame(rows)


# ------------------------------------------------------------------ noise band relatives

def noise_vwap_exit(bars, lookback=14):
    """Nimble's entry, checked every half hour, but the only exits are a half-hourly close back through VWAP or
    15:50. No exit at the band."""
    days, rows = _days(bars), []
    moves = np.array([np.abs(g["close"].values / g["open"].iloc[0] - 1) for _, g in days])
    for i in range(lookback, len(days)):
        d, g = days[i]
        o, _, _, c, _ = _cols(g)
        sigma, pc = moves[i - lookback:i].mean(axis=0), days[i - 1][1]["close"].iloc[-1]
        up, dn = max(o[0], pc) * (1 + sigma), min(o[0], pc) * (1 - sigma)
        vwap, _ = session_vwap(g)
        pos, ret, n, entry = 0, 0.0, 0, 0.0
        for k in range(5, 72, 6):               # closes at 10:00, 10:30 ... 15:30
            if pos and pos * (c[k] - vwap[k]) < 0:
                ret += pos * (o[k + 1] / entry - 1)
                pos = 0
            if pos == 0:
                side = 1 if c[k] > up[k] else -1 if c[k] < dn[k] else 0
                if side:
                    pos, entry, n = side, o[k + 1], n + 1
        if pos:
            ret += pos * (o[FLAT] / entry - 1)
        rows.append((d, ret, n))                # flat days count as zero, as in Nimble's own test
    return _frame(rows)


def basket_average(frames, at_least=5):
    """Equal-weight daily average of net results across the basket. Days with fewer than five names are dropped."""
    wide = pd.concat([f.set_index("date")["ret"] for f in frames], axis=1)
    wide = wide[wide.notna().sum(axis=1) >= at_least]
    return wide.mean(axis=1).rename("ret").rename_axis("date").reset_index()


# ------------------------------------------------------------------ breakouts

def big_candle(bars, bars_per_candle=12, mult=2.5, stop_pct=0.005, average=200):
    """A candle whose range is more than 2.5 times the average of the 200 before it and that closes in its top or
    bottom quarter: follow it with a 0.5% stop to 15:50. First one a day, signals up to 15:00."""
    days, n = _days(bars), bars_per_candle
    per_day = 78 // n
    size = np.array([[(g["high"].values[j * n:(j + 1) * n].max() - g["low"].values[j * n:(j + 1) * n].min())
                      / g["open"].values[j * n] for j in range(per_day)] for _, g in days]).ravel()
    usual = pd.Series(size).rolling(average).mean().shift(1).values      # the 200 candles before this one
    rows = []
    for i, (d, g) in enumerate(days):
        o, h, l, c, _ = _cols(g)
        for j in range(per_day):
            k = (j + 1) * n - 1
            m = i * per_day + j
            if k > LAST_SIGNAL:
                break
            if not size[m] > mult * usual[m]:
                continue
            hi, lo = h[j * n:k + 1].max(), l[j * n:k + 1].min()
            where = (c[k] - lo) / (hi - lo)
            side = 1 if where >= 0.75 else -1 if where <= 0.25 else 0
            if side:
                rows.append((d, bracket(g, k + 1, side, o[k + 1] * (1 - side * stop_pct)), 1))
                break
    return _frame(rows)


def first_hour_break(bars, hold=36):
    """Range 09:30 to 10:30. First later 5-minute close beyond it, up to 15:00. Stop at the other side, out after
    180 minutes or at 15:50."""
    rows = []
    for d, g in _days(bars):
        _, h, l, c, _ = _cols(g)
        hi, lo = h[:12].max(), l[:12].min()
        for k in range(12, LAST_SIGNAL + 1):
            side = 1 if c[k] > hi else -1 if c[k] < lo else 0
            if side:
                r = _safe(g, k + 1, side, lo if side == 1 else hi, None, min(k + 1 + hold, FLAT))
                if r is not None:
                    rows.append((d, r, 1))
                break
    return _frame(rows)


def _safe(g, first, side, stop, target, flat=FLAT):
    """bracket(), but no trade when the entry has already gapped to or through the stop."""
    return bracket(g, first, side, stop, target, flat) if side * (g["open"].iloc[first] - stop) > 0 else None


def volatility_long(bars, share=0.5):
    """Long only. First 5-minute close above today's open plus half the prior day's range, up to 15:00. Out on a
    close back under VWAP or at 15:50."""
    days, rows = _days(bars), []
    for (_, p), (d, g) in zip(days, days[1:]):
        o, _, _, c, _ = _cols(g)
        level = o[0] + share * (p["high"].max() - p["low"].min())
        vwap, _ = session_vwap(g)
        hits = np.flatnonzero(c[:LAST_SIGNAL + 1] > level)
        if len(hits):
            first = hits[0] + 1
            under = [k for k in range(first, FLAT) if c[k] < vwap[k]]
            out = under[0] + 1 if under else FLAT
            rows.append((d, o[out] / o[first] - 1, 1))
    return _frame(rows)


def small_target_range(bars, target_r=0.5):
    """Bell's entry with the stop at the far side of the opening range and a target of half the risk."""
    sig, rows = qualifying(bars), []
    for d, g in _days(bars):
        if sig[d]:
            k, side = sig[d][0]
            o, h, l, _, _ = _cols(g)
            stop = l[:3].min() if side == 1 else h[:3].max()
            risk = side * (o[k + 1] - stop)
            if risk > 0:
                rows.append((d, bracket(g, k + 1, side, stop, o[k + 1] + side * target_r * risk), 1))
    return _frame(rows)


# ------------------------------------------------------------------ before the open

def load_early(path):
    """04:00 to 09:25 bars. engine.load_bars drops these."""
    df = pd.read_csv(path)
    ts = pd.to_datetime(df["timestamp"], utc=True).dt.tz_convert("America/New_York")
    df = df.assign(timestamp=ts).set_index("timestamp").sort_index()
    df = df[["open", "high", "low", "close", "volume"]].astype(float).between_time("04:00", "09:25")
    return df[~df.index.duplicated()]


def _early(early, at_least=12):
    return {d: g for d, g in early.groupby(early.index.date) if len(g) >= at_least}


def early_range(bars, early, how="far"):
    """Range from 04:00 to 09:30. how='far' or 'mid': follow the first 5-minute close beyond it (up to 15:00), stop
    at the other side or the midpoint. how='fade': a bar closing 10:00 to 14:00 that pokes beyond the range and
    closes back inside: take the other side, stop at the day's extreme so far, target the midpoint."""
    pre, rows = _early(early), []
    for d, g in _days(bars):
        if d not in pre:
            continue
        _, h, l, c, _ = _cols(g)
        hi, lo = pre[d]["high"].max(), pre[d]["low"].min()
        mid = (hi + lo) / 2
        for k in range(5, 54) if how == "fade" else range(0, LAST_SIGNAL + 1):
            if how == "fade":
                side = 0 if not lo < c[k] < hi else -1 if h[k] > hi else 1 if l[k] < lo else 0
                stop = h[:k + 1].max() if side == -1 else l[:k + 1].min()
                goal = mid
                if side and side * (mid - g["open"].iloc[k + 1]) <= 0:
                    side = 0
            else:
                side = 1 if c[k] > hi else -1 if c[k] < lo else 0
                stop, goal = (mid if how == "mid" else lo if side == 1 else hi), None
            if side:
                r = _safe(g, k + 1, side, stop, goal)
                if r is not None:
                    rows.append((d, r, 1))
                break
    return _frame(rows)


def early_lean(bars, early, push=0.003):
    """If 04:00 to 09:30 moved more than 0.3% one way, follow it from 09:35 to 11:00."""
    pre, rows = _early(early), []
    for d, g in _days(bars):
        if d in pre:
            move = pre[d]["close"].iloc[-1] / pre[d]["open"].iloc[0] - 1
            if abs(move) > push:
                o = g["open"].values
                rows.append((d, (1 if move > 0 else -1) * (o[18] / o[1] - 1), 1))
    return _frame(rows)


# ------------------------------------------------------------------ pairs

def pair(a, b, lookback=14, width=2.0):
    """When the gap between two funds' moves since the open exceeds two of its own 14-day standard deviations for
    that time of day (closes 10:00 to 15:00), buy the laggard and short the leader, half the pot each. Out when the
    gap has halved or at 15:50. One trade a day."""
    da, db = dict(_days(a)), dict(_days(b))
    days = sorted(set(da) & set(db))
    gaps = np.array([(da[d]["close"].values / da[d]["open"].iloc[0]) - (db[d]["close"].values / db[d]["open"].iloc[0])
                     for d in days])
    rows = []
    for i in range(lookback, len(days)):
        d, x = days[i], gaps[i]
        sd = gaps[i - lookback:i].std(axis=0, ddof=1)
        hits = [k for k in range(5, LAST_SIGNAL + 1) if abs(x[k]) > width * sd[k]]
        if not hits:
            continue
        k = hits[0]
        side = -1 if x[k] > 0 else 1                      # a has led: short a, buy b
        back = [j for j in range(k + 1, FLAT) if -side * x[j] <= abs(x[k]) / 2]
        out = back[0] + 1 if back else FLAT
        oa, ob = da[d]["open"].values, db[d]["open"].values
        rows.append((d, side * 0.5 * ((oa[out] / oa[k + 1] - 1) - (ob[out] / ob[k + 1] - 1)), 1))
    return _frame(rows)


# ------------------------------------------------------------------ the declared list: 36 variants

SINGLE = [   # name, params, symbols, function of one symbol's bars
    ("closing-pressure reversal", "last half hour 0.3%+, other side next day", ("SPY", "QQQ", "IWM"), closing_pressure),
    ("turn of the month", "last session and first three, open to close", ("SPY", "QQQ", "IWM"), turn_of_month),
    ("noise band, VWAP exit only", "Nimble's entry, no exit at the band", ("QQQ",), noise_vwap_exit),
    ("large candle, 60 minutes", "2.5x the 200-candle average, 0.5% stop", ("SPY", "QQQ", "IWM", "GLD"), lambda b: big_candle(b, 12)),
    ("large candle, 30 minutes", "2.5x the 200-candle average, 0.5% stop", ("SPY", "QQQ", "IWM", "GLD"), lambda b: big_candle(b, 6)),
    ("first-hour range break", "stop at far side, 180 minutes", ("QQQ", "SPY"), first_hour_break),
    ("long-only volatility breakout", "half the prior range, VWAP exit", ("QQQ", "SPY"), volatility_long),
    ("opening range, 0.5R target", "Bell's entry, stop at far side", ("QQQ", "SPY"), small_target_range),
]
EARLY = [    # these also need the bars before 09:30
    ("pre-market range break", "stop at far side", ("SPY", "QQQ", "IWM"), lambda b, e: early_range(b, e, "far")),
    ("pre-market range break, midpoint stop", "stop at midpoint", ("SPY", "QQQ", "IWM"), lambda b, e: early_range(b, e, "mid")),
    ("pre-market range fade", "poke and close back inside, to midpoint", ("SPY", "QQQ", "IWM"), lambda b, e: early_range(b, e, "fade")),
    ("overnight lean", "0.3%+ from 04:00, 09:35 to 11:00", ("QQQ", "SPY"), early_lean),
]
PAIRS = [
    ("month-end rebalancing", "SPY against TLT, 2 points apart", ("SPY", "TLT"), month_end_rebalance),
    ("intraday pair", "2 deviations, out when halved", ("SPY", "QQQ"), pair),
    ("intraday pair", "2 deviations, out when halved", ("XLF", "SPY"), pair),
]
# plus one: Nimble's rules on the ten-share BASKET at a 2 bp cost, judged on the basket's daily average
