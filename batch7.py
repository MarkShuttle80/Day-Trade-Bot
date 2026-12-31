"""Seventh research batch: seven intraday ideas from the queue, declared in research/log.md on 31 December 2026.

Every rule reads a signal at a bar's close and fills at the next bar's open. Called from research.py, which
removes the lock-box before anything here sees the data. Each function returns one row per day traded: date,
ret (before costs), trades. `after_costs` then takes the round-trip cost off every trade.
"""
import numpy as np
import pandas as pd

BARS = 78
FLAT = 76   # the 15:50 bar; positions leave at its open
HALF_HOURS = range(5, 66, 6)       # bars that close at 10:00, 10:30 ... 15:00
QUARTER_HOURS = range(2, 66, 3)    # bars that close at 09:45, 10:00 ... 15:00


def _cols(g):
    return tuple(g[c].values for c in ("open", "high", "low", "close", "volume"))


def _days(bars):
    """[(date, day)] for full sessions only, in order."""
    return [(d, g) for d, g in bars.groupby(bars.index.date) if len(g) == BARS]


def _frame(rows):
    return pd.DataFrame(rows, columns=["date", "ret", "trades"])


def after_costs(df, cost):
    return df.assign(ret=df["ret"] - cost * df["trades"])


def bracket(g, first, direction, stop=None, target=None, flat=FLAT):
    """Return before costs of a trade opened at bar `first`'s open. Stop before target within a bar; gaps fill at the
    worse open for a stop, and at the target price (never better) for a target."""
    o, h, l, _, _ = _cols(g)
    entry = o[first]
    for k in range(first, flat):
        if stop is not None:
            if (l[k] <= stop) if direction == 1 else (h[k] >= stop):
                px = min(o[k], stop) if direction == 1 else max(o[k], stop)
                return direction * (px / entry - 1)
        if target is not None:
            if (h[k] >= target) if direction == 1 else (l[k] <= target):
                return direction * (target / entry - 1)
    return direction * (o[flat] / entry - 1)


def session_vwap(g):
    _, h, l, c, v = _cols(g)
    typical = (h + l + c) / 3
    vol = np.maximum(np.cumsum(v), 1)
    vwap = np.cumsum(typical * v) / vol
    var = np.cumsum(typical ** 2 * v) / vol - vwap ** 2
    return vwap, np.sqrt(np.maximum(var, 0))


def level_breakout(bars, level="prior day", lookback=14, target_r=2.5):
    """Queue 3. First 30-minute close beyond the prior day's range, or beyond the noise band."""
    days, rows = _days(bars), []
    moves = np.array([np.abs(g["close"].values / g["open"].iloc[0] - 1) for _, g in days])
    for i in range(lookback, len(days)):
        d, g = days[i]
        p = days[i - 1][1]
        o, h, l, c, _ = _cols(g)
        pc, sigma = p["close"].iloc[-1], moves[i - lookback:i].mean(axis=0)
        for k in HALF_HOURS:
            if level == "prior day":
                up, dn = p["high"].max(), p["low"].min()
            else:
                up, dn = max(o[0], pc) * (1 + sigma[k]), min(o[0], pc) * (1 - sigma[k])
            side = 1 if c[k] > up else -1 if c[k] < dn else 0
            stop = (h[k - 5:k + 1].max() + l[k - 5:k + 1].min()) / 2
            if side and side * (c[k] - stop) > 0:
                risk = side * (o[k + 1] - stop)
                if risk > 0:
                    rows.append((d, bracket(g, k + 1, side, stop, o[k + 1] + side * target_r * risk), 1))
                break
    return _frame(rows)


def turnaround_tuesday(bars):
    """Queue 4. After a weak Monday, buy Tuesday's first 15-minute close back above Monday's low."""
    days, rows = _days(bars), []
    for (pd_, p), (d, g) in zip(days, days[1:]):
        if pd_.weekday() != 0 or (d - pd_).days != 1:
            continue
        hi, lo, pc = p["high"].max(), p["low"].min(), p["close"].iloc[-1]
        if hi <= lo or (pc - lo) / (hi - lo) > 0.2:
            continue
        o, _, l, c, _ = _cols(g)
        mid = (hi + lo) / 2
        for k in QUARTER_HOURS:
            if c[k] >= lo:
                if o[k + 1] < mid:
                    rows.append((d, bracket(g, k + 1, 1, l[:k + 1].min() * 0.995, mid), 1))
                break
    return _frame(rows)


def rsi(close, n):
    """Wilder's RSI on one continuous series."""
    move = close.diff()
    up = move.clip(lower=0).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    down = (-move.clip(upper=0)).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    return 100 * up / (up + down)


def rsi_dip(bars, stop_pct=0.015):
    """Queue 5. Buy when three short RSIs are stretched together; leave on a close above the 5-bar average."""
    c = bars["close"]
    dip = (rsi(c, 2) < 10) & (rsi(c, 3) < 20) & (rsi(c, 5) < 30)
    above = c > c.rolling(5).mean()
    rows = []
    for d, g in _days(bars):
        sig, out = dip.loc[g.index].values, above.loc[g.index].values
        o, _, l, _, _ = _cols(g)
        ret, n, k = 0.0, 0, 5
        while k <= 71:                      # signals from 10:00 to 15:30
            if not sig[k]:
                k += 1
                continue
            first, stop = k + 1, o[k + 1] * (1 - stop_pct)
            for j in range(first, FLAT):
                if l[j] <= stop:
                    px = min(o[j], stop)
                    break
                if out[j]:
                    px, j = o[j + 1], j + 1
                    break
            else:
                px, j = o[FLAT], FLAT
            ret += px / o[first] - 1
            n += 1
            k = max(j, k + 1)
        if n:
            rows.append((d, ret, n))
    return _frame(rows)


def flush(bars, lookback=14, volume_mult=3.0):
    """Queue 6. First heavy-volume bar below the five-day low that closes in the top half of its range."""
    days, rows = _days(bars), []
    vols = np.array([g["volume"].values for _, g in days])
    lows = np.array([g["low"].min() for _, g in days])
    for i in range(lookback, len(days)):
        d, g = days[i]
        _, h, l, c, v = _cols(g)
        o = g["open"].values
        usual, floor = vols[i - lookback:i].mean(axis=0), lows[i - 5:i].min()
        for k in range(0, 72):
            if l[k] < floor and v[k] >= volume_mult * usual[k] and h[k] > l[k] and c[k] >= (h[k] + l[k]) / 2:
                if o[k + 1] > l[k]:
                    rows.append((d, bracket(g, k + 1, 1, l[k]), 1))
                break
    return _frame(rows)


def orb_published(bars, volume_mult=1.5, target_r=2.4):
    """Queue 7. The vendor's opening range breakout as written, including its volume test."""
    rows = []
    for d, g in _days(bars):
        o, h, l, c, v = _cols(g)
        hi, lo, base = h[:3].max(), l[:3].min(), v[:3].sum()
        for k in range(5, 66, 3):
            side = 1 if c[k] > hi else -1 if c[k] < lo else 0
            if side and v[k - 2:k + 1].sum() >= volume_mult * base:
                stop = (hi + lo) / 2
                risk = side * (o[k + 1] - stop)
                if risk > 0:
                    rows.append((d, bracket(g, k + 1, side, stop, o[k + 1] + side * target_r * risk, flat=77), 1))
                break
    return _frame(rows)


def vwap_breakout(bars, width=2.0):
    """Queue 8. Go with a close beyond two deviations from VWAP; leave on a close back through VWAP."""
    rows = []
    for d, g in _days(bars):
        o, _, _, c, _ = _cols(g)
        vwap, sd = session_vwap(g)
        pos, ret, n, entry = 0, 0.0, 0, 0.0
        for k in range(6, FLAT):
            if pos and pos * (c[k] - vwap[k]) < 0:
                ret += pos * (o[k + 1] / entry - 1)
                pos = 0
            if pos == 0 and k + 1 < FLAT:
                side = 1 if c[k] > vwap[k] + width * sd[k] else -1 if c[k] < vwap[k] - width * sd[k] else 0
                if side:
                    pos, entry, n = side, o[k + 1], n + 1
        if pos:
            ret += pos * (o[FLAT] / entry - 1)
        if n:
            rows.append((d, ret, n))
    return _frame(rows)


def atr_channel(bars, lookback=14):
    """Queue 9. Go with the first 30-minute close more than one daily ATR from the prior close."""
    days, rows = _days(bars), []
    hi = np.array([g["high"].max() for _, g in days])
    lo = np.array([g["low"].min() for _, g in days])
    cl = np.array([g["close"].iloc[-1] for _, g in days])
    prev = np.concatenate([[np.nan], cl[:-1]])
    tr = np.fmax(hi - lo, np.fmax(np.abs(hi - prev), np.abs(lo - prev)))
    for i in range(lookback, len(days)):
        d, g = days[i]
        c, atr = g["close"].values, tr[i - lookback:i].mean()
        for k in HALF_HOURS:
            side = 1 if c[k] > cl[i - 1] + atr else -1 if c[k] < cl[i - 1] - atr else 0
            if side:
                rows.append((d, bracket(g, k + 1, side), 1))
                break
    return _frame(rows)


def macd_trend(bars):
    """Queue 10. MACD signal crosses taken only with the 200-bar trend."""
    c = bars["close"]
    macd = c.ewm(span=12, adjust=False).mean() - c.ewm(span=26, adjust=False).mean()
    gap = macd - macd.ewm(span=9, adjust=False).mean()
    trend = np.sign(c - c.ewm(span=200, adjust=False, min_periods=200).mean()).fillna(0)
    cross = pd.Series(np.where((gap > 0) & (gap.shift(1) <= 0), 1, np.where((gap < 0) & (gap.shift(1) >= 0), -1, 0)), bars.index)
    rows = []
    for d, g in _days(bars):
        o, x, t = g["open"].values, cross.loc[g.index].values, trend.loc[g.index].values
        pos, ret, n, entry = 0, 0.0, 0, 0.0
        for k in range(5, FLAT):
            if pos and x[k] == -pos:
                ret += pos * (o[k + 1] / entry - 1)
                pos = 0
            if pos == 0 and k <= 71 and x[k] and x[k] == t[k]:
                pos, entry, n = int(x[k]), o[k + 1], n + 1
        if pos:
            ret += pos * (o[FLAT] / entry - 1)
        if n:
            rows.append((d, ret, n))
    return _frame(rows)


# (strategy, params, symbols, function). Fourteen variants, one per symbol and row, exactly as declared.
VARIANTS = [
    ("prior-day range breakout", "30m close, mid-bar stop, 2.5R", ("QQQ",), lambda b: level_breakout(b, "prior day")),
    ("noise band breakout with fixed stop", "30m close, mid-bar stop, 2.5R", ("QQQ",), lambda b: level_breakout(b, "noise")),
    ("turnaround Tuesday", "weak Monday, reclaim of its low", ("SPY", "QQQ"), turnaround_tuesday),
    ("short RSI dip-buy", "RSI 2/3/5 below 10/20/30", ("SPY", "QQQ"), rsi_dip),
    ("flush below 5-day low", "3x volume, top-half close", ("SPY", "QQQ", "IWM"), flush),
    ("opening range breakout as published", "15m, 1.5x volume, 2.4R", ("SPY", "QQQ"), orb_published),
    ("VWAP two-deviation breakout", "out through VWAP", ("QQQ",), vwap_breakout),
    ("ATR channel breakout", "14-day ATR from prior close", ("QQQ",), atr_channel),
    ("MACD with 200-bar trend", "12/26/9 on 5m bars", ("QQQ",), macd_trend),
]
