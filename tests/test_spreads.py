"""Replay random-walk days through the three option-selling bots with a fake broker.

    python tests/test_spreads.py

Checks the rules, not profitability: every loss is capped, nothing is held past 15:15,
one attempt a day, and the three bots keep separate pots.
"""
import os
import sys
import tempfile
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import paper_bot as pb  # noqa: E402
import spread_bot as sb  # noqa: E402
from engine import Config, daily_iv, synthetic_bars  # noqa: E402
from test_bot import FakeBroker  # noqa: E402


class SpreadBroker(FakeBroker):
    def open_spread(self, legs, qty, credit):
        self.held = [(leg["symbol"], qty, 0.0) for leg in legs]
        return qty, round(credit, 2)

    def close_spread(self, legs, qty, debit, max_debit):
        self.held = []
        return qty, round(min(max(debit, 0.0), max_debit), 2)

    def close_all(self):
        self.held = []


def main():
    cfg = Config()
    pb.publish = lambda pos=None, bot=None: None
    seeds = {"SPY": (680, 1), "QQQ": (610, 2), "IWM": (250, 3)}
    bars = {s: synthetic_bars(70, px, seed) for s, (px, seed) in seeds.items()}
    ivs = daily_iv(bars["SPY"], cfg)
    days = [d for d in sorted(set(bars["SPY"].index.date)) if ivs.get(d) == ivs.get(d)][:40]
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        for day in days:
            for bot in sb.VARIANTS:
                sb.run(SpreadBroker(bars, day, float(ivs.get(day)) * 1.3, cfg), cfg, bot)
        trades, daily = pd.read_csv(pb.TRADES), pd.read_csv(pb.DAILY)

    assert set(daily.bot) == set(sb.VARIANTS) and len(daily) == len(days) * 3, "one daily row per bot per day"
    assert daily.groupby(["bot", "date"]).size().max() == 1
    assert (trades.groupby(["bot", "date"]).size() <= 1).all(), "more than one attempt in a day"
    assert (trades.exit_time <= "15:16:00").all(), "held past the flat time"
    for bot, v in sb.VARIANTS.items():
        t = trades[trades.bot == bot]
        assert len(t) >= 5, f"{bot}: too few trades to test ({len(t)})"
        worst = (v["width"] + 0.10) * 100 * sb.MAX_CONTRACTS + 20
        assert t.pnl_usd.min() >= -worst, f"{bot}: loss {t.pnl_usd.min()} beyond the cap {worst}"
        assert (t.option_entry >= sb.MIN_CREDIT).all()
        # the pot column must follow this bot's own trades only
        pots = [cfg.pot_usd] + list(t.pot_usd)
        assert all(abs(pots[i + 1] - pots[i] - p) < 0.02 for i, p in enumerate(t.pnl_usd)), f"{bot}: pot does not reconcile"
        print(f"{bot}: {len(t)} trades, exits {t.reason.value_counts().to_dict()}, worst USD {t.pnl_usd.min():.0f}, "
              f"contracts {sorted(t.contracts.unique())}")
    print("OK: caps held, flat by 15:15, one attempt a day, separate pots reconcile.")


if __name__ == "__main__":
    main()
