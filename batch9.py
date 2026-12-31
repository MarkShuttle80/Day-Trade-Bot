"""Ninth research batch: three textbook day-trading setups Mark sent on 31 December 2026, declared in
research/log.md before running. Each has a plain version and one adapted version whose only change is the
market condition the source itself names (range days for the fade, trend days for the pullback), measured
with Nimble's noise band so the condition is fixed in advance and not fitted.

Every rule reads a signal at a bar's close and fills at the next bar's open. Called from research.py, which
removes the lock-box first. Each function returns one row per day traded: date, ret (before costs), trades.
"""
import numpy as np

from batch7 import BARS, FLAT, _cols, _days, _frame, rsi, session_vwap  # noqa: F401

LOOKBACK = 14


CAUTIOUS = True   # when a 5-minute bar touches both stop and target: True counts the stop, False the target


def exit_at(g, first, direction, stop, target, flat=FLAT):
    """(return before costs, bar the trade ended on) for a trade opened at bar `first`'s open.
    A gap through the stop fills at the worse open. When one bar touches both stop and target the order
    is unknowable from 5-minute bars: CAUTIOUS counts the stop (the declared verdict), the other setting
    counts the target and is reported only as an upper bound. These setups use tight stops and targets, so
    the two can differ by several basis points a day; if they straddle zero the answer needs 1-minute bars."""
    o, h, l, _, _ = _cols(g)
    entry = o[first]
    for k in range(first, flat):
        hit_stop = (l[k] <= stop) if direction == 1 else (h[k] >= stop)
        hit_target = (h[k] >= target) if direction == 1 else (l[k] <= target)
        gapped = (o[k] <= stop) if direction == 1 else (o[k] >= stop)
        if hit_stop and (CAUTIOUS or not hit_target or gapped):
            px = min(o[k], stop) if direction == 1 else max(o[k], stop)
            return direction * (px / entry - 1), k
        if hit_target:
            return direction * (target / entry - 1), k
    return direction * (o[flat] / entry - 1), flat


def _band(days, i):
    """Nimble's noise band for day i from the 14 days before it: (upper, lower) at every bar."""
    g, p = days[i][1], days[i - 1][1]
    moves = np.array([np.abs(d["close"].values / d["open"].iloc[0] - 1) for _, d in days[i - LOOKBACK:i]])
    sigma = moves.mean(axis=0)
    o0, pc = g["open"].iloc[0], p["close"].iloc[-1]
    return max(o0, pc) * (1 + sigma), min(o0, pc) * (1 - sigma)


def vwap_fade(bars, width=2.0, regime=None, max_trades=3):
    """A bar closes beyond VWAP plus or minus two deviations, the next bar closes back inside: fade it.
    Target VWAP, stop beyond the two bars' extreme. regime='range': only while price is inside the noise band."""
    days, rows = _days(bars), []
    for i in range(LOOKBACK, len(days)):
        d, g = days[i]
        o, h, l, c, _ = _cols(g)
        vwap, sd = session_vwap(g)
        up, dn = _band(days, i)
        ret, n, free = 0.0, 0, 7
        for k in range(7, FLAT - 1):
            if k < free or n >= max_trades:
                continue
            hi, lo = vwap[k - 1] + width * sd[k - 1], vwap[k - 1] - width * sd[k - 1]
            side = -1 if c[k - 1] > hi and c[k] < vwap[k] + width * sd[k] else \
                1 if c[k - 1] < lo and c[k] > vwap[k] - width * sd[k] else 0
            if not side or (regime == "range" and not dn[k] < c[k] < up[k]):
                continue
            entry = o[k + 1]
            stop = max(h[k - 1], h[k]) if side == -1 else min(l[k - 1], l[k])
            target = vwap[k]
            if side * (entry - stop) > 0 and side * (target - entry) > 0:
                r, end = exit_at(g, k + 1, side, stop, target)
                ret, n, free = ret + r, n + 1, end + 1
        if n:
            rows.append((d, ret, n))
    return _frame(rows)


def ema_pullback(bars, regime=None, target_r=2.0, max_trades=2, window=None):
    """Trend (9 above 20 EMA, price above VWAP), a bar dips to the fast EMA but closes above the slow one,
    the next bar closes above that bar's high: join the trend. Stop under the pullback, target 2R. Mirror for
    downtrends. regime='trend': only while price is outside the noise band on the trend's side.
    window=(first, last): only trigger bars in that range, e.g. (11, 29) for closes from 10:30 to 12:00."""
    days, rows = _days(bars), []
    close = bars["close"]
    e9 = close.ewm(span=9, adjust=False).mean()
    e20 = close.ewm(span=20, adjust=False).mean()
    for i in range(LOOKBACK, len(days)):
        d, g = days[i]
        o, h, l, c, _ = _cols(g)
        f, s = e9.loc[g.index].values, e20.loc[g.index].values
        vwap, _ = session_vwap(g)
        up, dn = _band(days, i)
        ret, n, free = 0.0, 0, 6
        for k in range(6, FLAT - 2):
            if k < free or n >= max_trades:
                continue
            side = 1 if f[k] > s[k] and c[k] > vwap[k] else -1 if f[k] < s[k] and c[k] < vwap[k] else 0
            if not side:
                continue
            dipped = (l[k] <= f[k] and c[k] >= s[k]) if side == 1 else (h[k] >= f[k] and c[k] <= s[k])
            go = (c[k + 1] > h[k]) if side == 1 else (c[k + 1] < l[k])
            if not (dipped and go):
                continue
            if regime == "trend" and not ((c[k + 1] > up[k + 1]) if side == 1 else (c[k + 1] < dn[k + 1])):
                continue
            if window and not window[0] <= k + 1 <= window[1]:
                continue
            entry = o[k + 2]
            stop = min(l[k], l[k + 1]) if side == 1 else max(h[k], h[k + 1])
            risk = side * (entry - stop)
            if risk > 0:
                r, end = exit_at(g, k + 2, side, stop, entry + side * target_r * risk)
                ret, n, free = ret + r, n + 1, end + 1
        if n:
            rows.append((d, ret, n))
    return _frame(rows)


def sweep_fade(bars, reclaim_within=3, target="mid"):
    """Price pushes through the prior day's high (or low) for the first time today and, within three bars,
    closes back inside: fade it. Stop beyond the sweep's extreme, target the middle of the prior day's range.
    One attempt per side per day."""
    days, rows = _days(bars), []
    for i in range(1, len(days)):
        d, g = days[i]
        p = days[i - 1][1]
        o, h, l, c, _ = _cols(g)
        pdh, pdl = p["high"].max(), p["low"].min()
        mid = (pdh + pdl) / 2
        vwap, _ = session_vwap(g)
        setups = []
        for side, level in ((-1, pdh), (1, pdl)):
            beyond = (h > level) if side == -1 else (l < level)
            if not beyond.any():
                continue
            k = int(np.argmax(beyond))
            for j in range(k, min(k + reclaim_within + 1, FLAT - 1)):
                if (c[j] < level) if side == -1 else (c[j] > level):
                    setups.append((j + 1, side, h[k:j + 1].max() if side == -1 else l[k:j + 1].min(),
                                   mid if target == "mid" else vwap[j]))
                    break
        ret, n, free = 0.0, 0, 0
        for first, side, stop, goal in sorted(setups):    # in time order, one position at a time
            entry = o[first]
            if first >= free and side * (entry - stop) > 0 and side * (goal - entry) > 0:
                r, end = exit_at(g, first, side, stop, goal)
                ret, n, free = ret + r, n + 1, end + 1
        if n:
            rows.append((d, ret, n))
    return _frame(rows)

def orb_vwap(bars, volume_mult=1.25):
    """15-minute opening range. A 15-minute candle closes beyond it on the same side of VWAP, on volume at
    least 25% above the average of the previous twenty 15-minute candles. Stop at the range midpoint. Half
    the position leaves at 1.5R and half at 2.5R. One trade a day, last signal at 15:00."""
    usual = (bars["volume"].rolling(60).mean().shift(1) * 3).reindex(bars.index)
    rows = []
    for d, g in _days(bars):
        o, h, l, c, v = _cols(g)
        vwap, _ = session_vwap(g)
        base = usual.loc[g.index].values
        hi, lo = h[:3].max(), l[:3].min()
        stop = (hi + lo) / 2
        for k in range(5, 66, 3):
            side = 1 if c[k] > hi and c[k] > vwap[k] else -1 if c[k] < lo and c[k] < vwap[k] else 0
            if side and base[k - 2] == base[k - 2] and v[k - 2:k + 1].sum() >= volume_mult * base[k - 2]:
                risk = side * (o[k + 1] - stop)
                if risk > 0:
                    a, _ = exit_at(g, k + 1, side, stop, o[k + 1] + side * 1.5 * risk)
                    b, _ = exit_at(g, k + 1, side, stop, o[k + 1] + side * 2.5 * risk)
                    rows.append((d, (a + b) / 2, 1))
                break
    return _frame(rows)


def vwap_pullback(bars, target_r=2.0, max_trades=2, reclaim_within=3):
    """Trend day (close above the 9 EMA, 9 above 21, RSI above 50, price above VWAP). A bar dips to VWAP
    without closing below it; within three bars a bar closes back above the 9 EMA: join the trend. Stop
    under the dip, target 2R. Mirror for downtrends."""
    close = bars["close"]
    e9 = close.ewm(span=9, adjust=False).mean()
    e21 = close.ewm(span=21, adjust=False).mean()
    strength = rsi(close, 14)
    rows = []
    for d, g in _days(bars):
        o, h, l, c, _ = _cols(g)
        f, s, r14 = e9.loc[g.index].values, e21.loc[g.index].values, strength.loc[g.index].values
        vwap, _ = session_vwap(g)
        ret, n, free = 0.0, 0, 7
        for k in range(7, FLAT - 2):
            if k < free or n >= max_trades:
                continue
            p = k - 1
            side = 1 if c[p] > f[p] > s[p] and r14[p] > 50 and c[p] > vwap[p] else \
                -1 if c[p] < f[p] < s[p] and r14[p] < 50 and c[p] < vwap[p] else 0
            if not side:
                continue
            if not ((l[k] <= vwap[k] <= c[k]) if side == 1 else (h[k] >= vwap[k] >= c[k])):
                continue
            for j in range(k + 1, min(k + reclaim_within + 1, FLAT - 1)):
                if (c[j] < vwap[j]) if side == 1 else (c[j] > vwap[j]):
                    break                                   # structure broken
                if (c[j] > f[j]) if side == 1 else (c[j] < f[j]):
                    entry = o[j + 1]
                    stop = l[k:j + 1].min() if side == 1 else h[k:j + 1].max()
                    risk = side * (entry - stop)
                    if risk > 0:
                        x, end = exit_at(g, j + 1, side, stop, entry + side * target_r * risk)
                        ret, n, free = ret + x, n + 1, end + 1
                    break
        if n:
            rows.append((d, ret, n))
    return _frame(rows)


VARIANTS = [
    ("VWAP band fade", "2 dev tag then reclaim, target VWAP", ("SPY", "QQQ"), vwap_fade),
    ("VWAP band fade, range days only", "as above, inside the noise band", ("SPY", "QQQ"), lambda b: vwap_fade(b, regime="range")),
    ("EMA pullback continuation", "9/20 EMA, 2R target", ("SPY", "QQQ"), ema_pullback),
    ("EMA pullback continuation, trend days only", "as above, outside the noise band", ("SPY", "QQQ"), lambda b: ema_pullback(b, regime="trend")),
    ("prior-day sweep fade", "reclaim within 3 bars, target mid-range", ("SPY", "QQQ", "IWM"), sweep_fade),
    # second set, sent the same morning: the same setups as adapted for SPY and QQQ
    ("prior-day sweep fade to VWAP", "reclaim within 3 bars, target VWAP", ("SPY", "QQQ"), lambda b: sweep_fade(b, target="vwap")),
    ("EMA pullback, mid-morning only", "triggers 10:30 to 12:00", ("SPY", "QQQ"), lambda b: ema_pullback(b, window=(11, 29))),
    ("15-minute opening range with VWAP and volume", "mid stop, half at 1.5R, half at 2.5R", ("SPY", "QQQ"), orb_vwap),
    ("VWAP pullback on trend days", "9/21 EMA, RSI 50, 2R target", ("SPY", "QQQ"), vwap_pullback),
]
