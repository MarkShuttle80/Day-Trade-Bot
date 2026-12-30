"""Replay random-walk days through the noise band bot and compare with the research back-test.

    python tests/test_noise.py

The bot and research.py must take the same positions at the same times, including across a hand-over.
"""
import os
import sys
import tempfile
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import noise_bot as nb  # noqa: E402
import paper_bot as pb  # noqa: E402
import research  # noqa: E402
from engine import Config, synthetic_bars  # noqa: E402
from test_bot import FakeBroker  # noqa: E402


class ShareBroker(FakeBroker):
    def __init__(self, bars, day, cfg, start="09:20"):
        super().__init__(bars, day, 0.2, cfg)
        self.all = bars
        self.t = pd.Timestamp(f"{day} {start}", tz="America/New_York").to_pydatetime()

    def history_bars(self, sym, days):
        b = self.all[sym]
        return b[b.index.date < self.t.date()]

    def trade_shares(self, sym, qty):
        return self.last_price(sym)


def main():
    cfg = Config()
    pb.publish = lambda pos=None, bot=None: None
    bars = {"QQQ": synthetic_bars(60, 610, 7)}
    days = sorted(set(bars["QQQ"].index.date))[16:56]
    expected = research.at_cost(0.0001, research.noise_band, bars["QQQ"], 14, 75).set_index("date")["ret"]   # out at 15:50, as the bot is
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        for i, day in enumerate(days):
            if i % 2:   # every other day, hand over at 15:10 and resume, as the GitHub run does
                nb.run(ShareBroker(bars, day, cfg), cfg, "noise-qqq", until="15:10")
                nb.run(ShareBroker(bars, day, cfg, start="15:12"), cfg, "noise-qqq", resume=True)
            else:
                nb.run(ShareBroker(bars, day, cfg), cfg, "noise-qqq")
        daily = pd.read_csv(pb.DAILY)
        trades = pd.read_csv(pb.TRADES) if pb.TRADES.exists() else pd.DataFrame()
    assert len(daily) == len(days), f"one daily row per session, got {len(daily)} for {len(days)}"
    assert (trades.exit_time <= "15:51:00").all(), "held past the close"
    pot, worst, active = cfg.pot_usd, 0.0, 0
    for _, r in daily.iterrows():
        d = pd.Timestamp(r["date"]).date()
        gross = r["day_pnl_usd"] / pot                      # bot's return on the pot, after its 1 bp cost
        exp = float(expected.get(d, 0.0))
        n = int(r["trades"])
        if n:
            active += 1
        tol = 0.0006 + 0.08 * abs(exp) + 0.0003 * n         # whole shares and fills 20 seconds after the bar
        worst = max(worst, abs(gross - exp))
        assert abs(gross - exp) < tol, f"{d}: bot {gross:.5f} vs research {exp:.5f} ({n} trades)"
        pot = r["pot_usd"]
    assert active >= 8, f"too few active days to test ({active})"
    print(f"OK: {len(days)} days, {active} with trades, {len(trades)} trades. Bot matches research.py "
          f"(largest daily gap {worst * 1e4:.1f} bps), including hand-overs at 15:10.")


if __name__ == "__main__":
    main()
