"""Replay random-walk days through the bot with a fake broker and compare with the backtest.

    python tests/test_bot.py

This proves the bot's own logic. It cannot prove the Alpaca connection.
"""
import os
import sys
import tempfile
from datetime import timedelta
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paper_bot as pb  # noqa: E402
from engine import Config, bs_price, candidate_trades, daily_iv, minutes_to_expiry, synthetic_bars, MINUTES_PER_YEAR  # noqa: E402


class FakeBroker:
    def __init__(self, bars: pd.DataFrame, day, iv: float, cfg: Config):
        self.day_bars = {s: b[b.index.date == day] for s, b in bars.items()}
        self.t = pd.Timestamp(f"{day} 09:20", tz="America/New_York").to_pydatetime()
        self.iv, self.cfg, self.held = iv, cfg, []

    def now(self):
        return self.t

    def sleep(self, s):
        self.t += timedelta(seconds=s)

    def session(self):
        return self.t.replace(hour=9, minute=30), self.t.replace(hour=16, minute=0)

    def completed_bars(self, sym):
        df = self.day_bars[sym]
        return df[df.index + pd.Timedelta(minutes=5) <= pd.Timestamp(self.t)].copy()

    def last_price(self, sym):
        df = self.day_bars[sym]
        cur = df[df.index <= pd.Timestamp(self.t)]
        if cur.empty:
            return float(df["open"].iloc[0])
        bar, start = cur.iloc[-1], cur.index[-1]
        frac = min((pd.Timestamp(self.t) - start).total_seconds() / 300, 1.0)
        # walk open -> low -> high -> close inside the bar so stops and targets can trigger
        pts = [bar["open"], bar["low"], bar["high"], bar["close"]]
        i = min(int(frac * 3), 2)
        return float(pts[i] + (pts[i + 1] - pts[i]) * (frac * 3 - i))

    def tradable(self, option):
        return True

    def _mid(self, option):
        sym, call, strike = pb.parse_occ(option)
        t = minutes_to_expiry(pd.Timestamp(self.t), 0) / MINUTES_PER_YEAR
        return bs_price(self.last_price(sym), strike, t, self.iv, self.cfg.risk_free, call)

    def quote(self, option):
        m = self._mid(option)
        return max(m - 0.02, 0.0), m + 0.02

    def buy(self, option, qty, limit):
        self.held = [(option, qty, limit)]
        return qty, round(limit, 2)

    def sell(self, option, qty, limit):
        self.held = []
        return qty, round(max(limit, 0.0), 2)

    def option_positions(self):
        return self.held


def main():
    cfg = Config()
    seeds = {"SPY": (680, 1), "QQQ": (610, 2), "IWM": (250, 3)}
    bars = {s: synthetic_bars(60, px, seed) for s, (px, seed) in seeds.items()}
    ivs = {s: daily_iv(b, cfg) for s, b in bars.items()}
    expected = {}
    for s, b in bars.items():
        for c in candidate_trades(s, b, cfg):
            expected.setdefault(c["date"], []).append(c)

    pb.publish = lambda pos=None: None  # no dashboard writes during the replay
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        days = sorted(d for d in expected)[:35]
        for day in days:
            pb.run(FakeBroker(bars, day, float(ivs["SPY"].get(day)), cfg), cfg)
        trades = pd.read_csv(pb.TRADES)
        daily = pd.read_csv(pb.DAILY)

    assert len(daily) == len(days), "one daily row per session"
    assert len(trades) > 10, f"too few trades to test ({len(trades)})"
    checked = ambiguous = 0
    for _, tr in trades.iterrows():
        day = pd.Timestamp(tr["date"]).date()
        match = [c for c in expected[day] if c["symbol"] == tr["symbol"]]
        assert match, f"bot traded {tr['symbol']} on {day} with no backtest signal"
        c = match[0]
        assert ("call" if c["direction"] == 1 else "put") == tr["side"], (day, tr["symbol"])
        entry = pd.Timestamp(f"{day} {tr['entry_time']}", tz="America/New_York")
        assert 0 <= (entry - c["entry_ts"]).total_seconds() < 300, (day, tr["symbol"], entry, c["entry_ts"])
        if tr["reason"] != c["reason"]:
            # tolerated in small numbers: one bar touching both levels, or a touch too brief for the poll
            ambiguous += 1
        assert tr["exit_time"] <= "15:16:00", "position held past the flat time"
        checked += 1
    assert ambiguous <= 0.1 * checked, f"{ambiguous} of {checked} exits differ from the backtest"
    risk_ok = (trades["option_entry"] * 100 * trades["contracts"] <= 0.05 * 4200).all()
    assert risk_ok, "a trade exceeded the risk budget"
    print(f"OK: {checked} bot trades over {len(days)} days match the backtest "
          f"(side, entry bar, exit reason; {ambiguous} exits differ on intra-bar timing). By symbol: "
          f"{trades['symbol'].value_counts().to_dict()}. Exits: {trades['reason'].value_counts().to_dict()}")


if __name__ == "__main__":
    main()
