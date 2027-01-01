"""Replay made-up days through the opening range bot and compare with the tested rule (batch9.orb_vwap).

    python tests/test_range.py

The bot must trade the same days, the same way round, from the same candle, and its result on each day must
match the research figure, including across a hand-over at 15:10. The stand-in broker walks each 5-minute
bar open, low, high, close, so for a long the stop is seen first (the cautious figure) and for a short the
target is seen first (the generous figure); the test compares with the matching one.
"""
import os
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch9 as b9  # noqa: E402
import paper_bot as pb  # noqa: E402
import range_bot as rb  # noqa: E402
from engine import Config  # noqa: E402
from test_batch9 import fine_walk_bars  # noqa: E402
from test_bot import FakeBroker  # noqa: E402


class ShareBroker(FakeBroker):
    def __init__(self, bars, day, cfg, start="09:20"):
        super().__init__(bars, day, 0.2, cfg)
        self.all = bars
        self.t = pd.Timestamp(f"{day} {start}", tz="America/New_York").to_pydatetime()

    def recent_bars(self, sym, days):
        b = self.all[sym]
        return b[b.index + pd.Timedelta(minutes=5) <= pd.Timestamp(self.t)]

    def trade_shares(self, sym, qty):
        """Orders sent in the first half minute of a bar fill at its open, the price the research assumes
        for an entry. Otherwise at the walked price, which is a little past any level just crossed."""
        df = self.day_bars[sym]
        cur = df[df.index <= pd.Timestamp(self.t)]
        if len(cur) and (pd.Timestamp(self.t) - cur.index[-1]).total_seconds() <= 30:
            return float(cur["open"].iloc[-1])
        return self.last_price(sym)


    def trade_shares_limit(self, sym, qty, limit, wait=20):
        """Fills at the market price when that is at or better than the limit; otherwise waits and goes at market."""
        self.limit_calls = getattr(self, "limit_calls", 0) + 1
        last = self.last_price(sym)
        if (qty > 0 and last <= limit + 1e-9) or (qty < 0 and last >= limit - 1e-9):
            return self.trade_shares(sym, qty), abs(qty)
        self.sleep(wait)
        return self.trade_shares(sym, qty), 0


def research_by_day(bars, rule=None):
    """{date: (side, first bar, cautious return, generous return)} after the 1 bp cost."""
    rule = rule or b9.orb_vwap
    seen, orig, out = [], b9.exit_at, {}

    def spy(g, first, direction, stop, target, flat=b9.FLAT):
        seen.append((g.index[0].date(), first, direction))
        return orig(g, first, direction, stop, target, flat)
    for cautious in (True, False):
        b9.CAUTIOUS = cautious
        b9.exit_at = spy
        df = rule(bars)
        b9.exit_at = orig
        for d, r in zip(df["date"], df["ret"]):
            out.setdefault(d, {})[cautious] = float(r) - 0.0001
    b9.CAUTIOUS = True
    sides = {d: (side, first) for d, first, side in seen}
    return {d: (sides[d][0], sides[d][1], v[True], v[False]) for d, v in out.items()}


def main():
    cfg = Config()
    pb.publish = lambda pos=None, bot=None, keep_open_file=False: None
    pb.heartbeat = lambda *a, **k: None
    pb.to_supabase = lambda table, row: None
    walk = fine_walk_bars(days=70, seed=12)
    walk[["open", "high", "low", "close"]] *= 600 / walk["open"].iloc[0]          # six whole shares in the pot
    shape = np.tile(1.8 - np.abs(np.linspace(-1, 1, 78)) * -1.0, len(walk) // 78)  # busier open and close
    walk["volume"] = (walk["volume"] * shape).astype(int)
    bars = {"SPY": walk}
    days = sorted(set(walk.index.date))[3:]
    expected = research_by_day(walk)
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        for i, day in enumerate(days):
            if i % 2:   # every other day, hand over at 15:10 and resume, as the GitHub run does
                rb.run(ShareBroker(bars, day, cfg), cfg, "range-spy", until="15:10")
                rb.run(ShareBroker(bars, day, cfg, start="15:12"), cfg, "range-spy", resume=True)
            else:
                rb.run(ShareBroker(bars, day, cfg), cfg, "range-spy")
        daily = pd.read_csv(pb.DAILY)
        trades = pd.read_csv(pb.TRADES) if pb.TRADES.exists() else pd.DataFrame()
    assert len(daily) == len(days), f"one daily row per session, got {len(daily)} for {len(days)}"
    assert (trades.exit_time <= "15:51:00").all(), "held past the close"
    traded, worst, handovers = 0, 0.0, 0
    for i, day in enumerate(days):
        mine = trades[trades.date == str(day)]
        exp = expected.get(day)
        assert (len(mine) > 0) == (exp is not None), f"{day}: bot traded {len(mine)} legs, research says {exp}"
        if exp is None:
            continue
        side, first, cautious, generous = exp
        assert set(mine.side) == {"long" if side == 1 else "short"}, f"{day}: wrong way round"
        want_entry = (pd.Timestamp(f"{day} 09:30") + pd.Timedelta(minutes=5 * first)).strftime("%H:%M")
        assert mine.entry_time.iloc[0][:5] == want_entry, f"{day}: entered {mine.entry_time.iloc[0]}, research {want_entry}"
        assert len(mine) == 2 and abs(mine.contracts.iloc[0] - mine.contracts.iloc[1]) <= 1, f"{day}: legs {list(mine.contracts)}"
        got = (mine.pnl_usd / (mine.contracts * mine.underlying_entry)).mean()   # the research weights the halves equally
        want = cautious if side == 1 else generous
        tol = 0.0006 + 0.06 * abs(want)                    # fills 20 seconds after the bar and one poll past a level
        worst = max(worst, abs(got - want))
        assert abs(got - want) < tol, f"{day}: bot {got:.5f} vs research {want:.5f} (side {side})"
        traded += 1
        handovers += (i % 2 == 1) and (mine.exit_time.max() > "15:10:00")
    assert traded >= 25, f"too few trades to test ({traded})"
    assert handovers >= 3, f"too few positions carried across a hand-over ({handovers})"
    reasons = trades.reason.value_counts().to_dict()
    assert all(reasons.get(k, 0) > 0 for k in ("stop", "target", "close")), reasons
    print(f"OK: {len(days)} days, {traded} trades. Bot matches batch9.orb_vwap on every day (largest gap "
          f"{worst * 1e4:.1f} bps), {handovers} positions carried across the 15:10 hand-over. Exits: {reasons}")

    # Version 1.1 with limit orders: the same days, the same way round, the same legs and reasons as version 1.0,
    # and no target exit worse than its target unless the limit went unfilled.
    plain_trades = trades
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        calls = 0
        for i, day in enumerate(days):
            brokers = [ShareBroker(bars, day, cfg)]
            if i % 2:
                rb.run(brokers[0], cfg, "range-spy-limit", until="15:10")
                brokers.append(ShareBroker(bars, day, cfg, start="15:12"))
                rb.run(brokers[1], cfg, "range-spy-limit", resume=True)
            else:
                rb.run(brokers[0], cfg, "range-spy-limit")
            calls += sum(getattr(b, "limit_calls", 0) for b in brokers)
        lim = pd.read_csv(pb.TRADES)
        lim_daily = pd.read_csv(pb.DAILY)
    key = ["date", "side", "contracts", "reason", "entry_time"]
    a, b = plain_trades[key].reset_index(drop=True), lim[key].reset_index(drop=True)
    assert len(a) == len(b) and (a.astype(str) == b.astype(str)).all().all(), "the limit version made different trades"
    assert set(lim.bot) == {"range-spy-limit"}
    gap = (lim.pnl_usd.values - plain_trades.pnl_usd.values) / (plain_trades.contracts * plain_trades.underlying_entry).values
    assert abs(gap).max() < 0.0015, f"limit version result strays from version 1.0 by {abs(gap).max():.5f}"
    assert calls >= traded + int((lim.reason == "target").sum()) // 2, "limit orders were not used"
    assert lim_daily.notes.fillna("").str.contains("at the limit").sum() >= traded
    print(f"OK: limit version makes the same {len(lim)} exits as version 1.0 on the same days; {calls} limit orders sent; "
          f"largest difference in a leg's result {abs(gap).max() * 1e4:.1f} bps.")

    # The order helper itself: part filled at the limit, the rest at market; a refused limit goes wholly at market.
    class Half(pb.AlpacaBroker):
        def __init__(self, fail=False):
            self.fail = fail

        def _limit(self, sym, qty, side, limit, wait):
            if self.fail:
                raise RuntimeError("refused")
            return 4, 100.0

        def trade_shares(self, sym, qty):
            self.sent = qty
            return 101.0
    h = Half()
    px, n = h.trade_shares_limit("SPY", -10, 100.0)
    assert n == 4 and h.sent == -6 and abs(px - (4 * 100 + 6 * 101) / 10) < 1e-9
    h = Half(fail=True)
    px, n = h.trade_shares_limit("SPY", 10, 100.0)
    assert n == 0 and h.sent == 10 and px == 101.0
    print("OK: limit helper fills the remainder at market and survives a refusal.")

    # The IWM trial that waits for SPY (batch10.confirmed): same days, same way round, same candle, same result.
    import batch10 as b10
    lead = walk
    iwm = fine_walk_bars(days=70, seed=31)
    iwm[["open", "high", "low", "close"]] *= 250 / iwm["open"].iloc[0]
    iwm["volume"] = (iwm["volume"] * shape).astype(int)
    iwm.index = lead.index
    both = {"IWM": iwm, "SPY": lead}
    exp2 = research_by_day(iwm, lambda b: b10.confirmed(b, lead))
    plain = research_by_day(iwm, b10.unchanged)
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        for i, day in enumerate(days):
            if i % 2:
                rb.run(ShareBroker(both, day, cfg), cfg, "range-iwm-spy", until="15:10")
                rb.run(ShareBroker(both, day, cfg, start="15:12"), cfg, "range-iwm-spy", resume=True)
            else:
                rb.run(ShareBroker(both, day, cfg), cfg, "range-iwm-spy")
        tr = pd.read_csv(pb.TRADES) if pb.TRADES.exists() else pd.DataFrame(columns=["date"])
    n2, waited, skipped = 0, 0, 0
    for day in days:
        mine, exp = tr[tr.date == str(day)], exp2.get(day)
        assert (len(mine) > 0) == (exp is not None), f"{day}: waiting bot traded {len(mine)} legs, research says {exp}"
        skipped += exp is None and day in plain
        if exp is None:
            continue
        side, first, cautious, generous = exp
        assert set(mine.side) == {"long" if side == 1 else "short"}, f"{day}: wrong way round"
        want_entry = (pd.Timestamp(f"{day} 09:30") + pd.Timedelta(minutes=5 * first)).strftime("%H:%M")
        assert mine.entry_time.iloc[0][:5] == want_entry, f"{day}: entered {mine.entry_time.iloc[0]}, research {want_entry}"
        got = (mine.pnl_usd / (mine.contracts * mine.underlying_entry)).mean() if len(mine) == 2 else None
        want = cautious if side == 1 else generous
        if got is not None:
            assert abs(got - want) < 0.0006 + 0.06 * abs(want), f"{day}: waiting bot {got:.5f} vs research {want:.5f}"
        waited += day in plain and plain[day][1] != first
        n2 += 1
    assert n2 >= 10, f"too few trades to test the waiting bot ({n2})"
    assert skipped >= 3, f"too few days where it rightly stood aside ({skipped})"
    print(f"OK: waiting bot matches batch10.confirmed on {n2} trades; stood aside on {skipped} days the plain rule "
          f"traded; entered later than the plain rule on {waited}.")


if __name__ == "__main__":
    main()
