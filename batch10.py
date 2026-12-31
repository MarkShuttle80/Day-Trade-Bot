"""Tenth research batch: an IWM desk. Declared in research/log.md on 31 December 2026 before running.

Mark asked for an IWM strategy. Every momentum rule so far has lost on IWM, but the one rule that has now
passed on SPY and QQQ (batch9.orb_vwap) has never been run on it. Three variants, nothing fitted:

  1. The passing rule, unchanged, on IWM.
  2. The same, but IWM's signal only counts once SPY has given the same signal that day. Reason: small
     companies react to the same news more slowly than large ones, so a small-cap break that the large-cap
     index has already confirmed is less likely to be noise.
  3. SPY leads: when SPY gives its signal, trade IWM the same way at once, with IWM's own opening range
     midpoint as the stop. Same reason, entered earlier.

Signals are read at a bar's close and filled at the next bar's open. Called from research.py, which removes
the lock-box first. Each function returns one row per day traded: date, ret (before costs), trades.
"""
import batch9
from batch7 import _cols, _days, _frame, session_vwap

VOLUME_MULT = 1.25
CANDLES = range(5, 66, 3)        # 15-minute candles closing 10:00 to 15:00


def qualifying(bars):
    """{date: [(k, side), ...]} every 15-minute candle that meets the entry test, in time order.
    The first entry of each list is the signal batch9.orb_vwap trades."""
    usual = (bars["volume"].rolling(60).mean().shift(1) * 3).reindex(bars.index)
    out = {}
    for d, g in _days(bars):
        o, h, l, c, v = _cols(g)
        vwap, _ = session_vwap(g)
        base = usual.loc[g.index].values
        hi, lo = h[:3].max(), l[:3].min()
        hits = []
        for k in CANDLES:
            side = 1 if c[k] > hi and c[k] > vwap[k] else -1 if c[k] < lo and c[k] < vwap[k] else 0
            if side and base[k - 2] == base[k - 2] and v[k - 2:k + 1].sum() >= VOLUME_MULT * base[k - 2]:
                hits.append((k, side))
        out[d] = hits
    return out


def _trade(g, k, side):
    """Enter at the open after candle k, stop at the opening range midpoint, half at 1.5R and half at 2.5R."""
    o, h, l, _, _ = _cols(g)
    stop = (h[:3].max() + l[:3].min()) / 2
    risk = side * (o[k + 1] - stop)
    if risk <= 0:
        return None
    a, _ = batch9.exit_at(g, k + 1, side, stop, o[k + 1] + side * 1.5 * risk)
    b, _ = batch9.exit_at(g, k + 1, side, stop, o[k + 1] + side * 2.5 * risk)
    return (a + b) / 2


def unchanged(bars):
    """Variant 1. Built from the pieces above; tests/test_batch10.py checks it equals batch9.orb_vwap."""
    sig, rows = qualifying(bars), []
    for d, g in _days(bars):
        if sig[d]:
            r = _trade(g, *sig[d][0])
            if r is not None:
                rows.append((d, r, 1))
    return _frame(rows)


def confirmed(bars, leader):
    """Variant 2. The first IWM candle that qualifies at or after the leader's first same-way signal."""
    mine, lead, rows = qualifying(bars), qualifying(leader), []
    for d, g in _days(bars):
        first = (lead.get(d) or [None])[0]
        if not first:
            continue
        for k, side in mine[d]:
            if k >= first[0] and side == first[1]:
                r = _trade(g, k, side)
                if r is not None:
                    rows.append((d, r, 1))
                break
    return _frame(rows)


def leader_signal(bars, leader):
    """Variant 3. Trade this fund on the leader's first signal of the day."""
    lead, rows = qualifying(leader), []
    for d, g in _days(bars):
        first = (lead.get(d) or [None])[0]
        if first:
            r = _trade(g, *first)
            if r is not None:
                rows.append((d, r, 1))
    return _frame(rows)


VARIANTS = [
    ("opening range with VWAP and volume, unchanged", "the rule that passed on SPY and QQQ", lambda iwm, spy: unchanged(iwm)),
    ("opening range with VWAP and volume, confirmed by SPY", "IWM signal counts once SPY has signalled the same way", confirmed),
    ("SPY leads: trade IWM on SPY's signal", "IWM range midpoint as the stop", leader_signal),
]
