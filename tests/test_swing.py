"""Checks on the bounce elves and on the rule 20 changes to the close-out and the audit.

    python tests/test_swing.py
"""
import json
import os
import sys
import tempfile
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace as NS
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import audit  # noqa: E402
import batch22  # noqa: E402
import paper_bot as pb  # noqa: E402
import swing_bot as sw  # noqa: E402
from engine import Config  # noqa: E402

NY = ZoneInfo("America/New_York")


class DayBroker:
    """One session of a made-up daily history. The price at 15:55 is that day's close."""
    def __init__(self, d, day, account, start="15:50", closes_at=16):
        self.d, self.day, self.account, self.closes_at, self.orders = d, day, account, closes_at, []
        h, m = map(int, start.split(":"))
        self.t = datetime(day.year, day.month, day.day, h, m, tzinfo=NY)

    def now(self):
        return self.t

    def sleep(self, s):
        self.t += timedelta(seconds=s)

    def session(self):
        return None if self.closes_at is None else (self.t.replace(hour=9, minute=30), self.t.replace(hour=self.closes_at, minute=0))

    def last_price(self, sym):
        return float(self.d.loc[self.day, "close"])

    def daily_history(self, sym, days=120):
        return self.d[[x < self.day for x in self.d.index]][["close", "high"]].tail(80)

    def held(self, sym):
        return self.account.get(sym, 0)

    def trade_shares(self, sym, qty):
        self.orders.append((sym, qty))
        self.account[sym] = self.account.get(sym, 0) + qty
        return self.last_price(sym)


def clear(day, bots=("bounce-spy",)):
    Path("state").mkdir(exist_ok=True)
    Path("state/today.json").write_text(json.dumps(dict(checked=f"{day} 13:20 UTC", allowed=list(bots))))


def made_up(n=420, seed=3):
    rng = np.random.default_rng(seed)
    days = [x.date() for x in pd.bdate_range("2024-01-02", periods=n)]
    warm = 100 * np.cumprod(np.full(35, 1.002))                      # 35 rising days: no signal is possible
    rest = warm[-1] * np.cumprod(1 + rng.normal(0.0003, 0.011, n - 35))
    c = np.concatenate([warm, rest])
    return pd.DataFrame(dict(open=c, close=c, high=c * (1 + np.abs(rng.normal(0, 0.004, n)))), index=days)


def main():
    cfg = Config()
    pb.to_supabase = lambda table, row: None
    pb.heartbeat = lambda *a, **k: None
    d = made_up()
    days = list(d.index)
    want = batch22.rsi_bounce(d)
    home = os.getcwd()

    # 1. Day by day, with a fresh broker each session (so everything it knows comes from its state file).
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        account, sent = {}, 0
        for k, day in enumerate(days[35:], start=35):
            clear(day)
            b = DayBroker(d, day, account)
            sw.run(b, cfg, "bounce-spy")
            if k % 7 == 0:                       # a second run the same day must do nothing
                again = DayBroker(d, day, account)
                assert "already decided" in sw.run(again, cfg, "bounce-spy") and not again.orders
            sent += len(b.orders)
            st = json.loads(Path("state/swing_bounce-spy.json").read_text())
            assert account.get("SPY", 0) == st["shares"], "the record and the account disagree"
            assert pb.swing_holdings() == ({"SPY": st["shares"]} if st["shares"] else {})
        trades = pd.read_csv(pb.TRADES)
        ledger = pd.read_csv(pb.SWING_ORDERS)
        daily = pd.read_csv(pb.DAILY)
    os.chdir(home)
    done = want.iloc[:len(trades)]
    assert len(trades) >= 25 and len(want) - len(trades) <= 1, (len(trades), len(want))
    bought = [r.split("bought ")[1][:10] for r in trades.reason]
    assert bought == [str(x) for x in done.date], "entered on different days from the tested rule"
    exit_days = [str(days[days.index(r.date) + r.held]) for r in done.itertuples()]
    assert list(trades.date.astype(str)) == exit_days, "left on different days from the tested rule"
    got = trades.pnl_usd / (trades.contracts * trades.underlying_entry) + sw.COST_BPS / 1e4
    assert np.abs(got.values - done.ret.values).max() < 2e-4, "results differ from the tested rule"
    assert (trades.contracts * trades.underlying_entry <= cfg.pot_usd * 1.6).all() and (trades.side == "long").all()
    assert len(ledger) == sent and len(daily) == len(trades), "every order in the ledger, a daily row only when a trade closes"
    assert (ledger.time.str[:5] == "15:55").all(), "orders must go at the decision time"

    # 2. Edge cases, each in a clean folder.
    def fresh(shares=0, entry=100.0, day=days[200]):
        os.chdir(tempfile.mkdtemp())
        Path("state").mkdir()
        if shares:
            Path("state/swing_bounce-spy.json").write_text(json.dumps(dict(
                symbol="SPY", shares=shares, entry_px=entry, entry_date=str(days[198]), entry_time="15:55:00", decided=str(days[199]))))
        return day
    day = fresh(shares=5)                        # holding, but the master has not cleared it today: sell
    b = DayBroker(d, day, {"SPY": 5})
    assert "position closed" in sw.run(b, cfg, "bounce-spy") and b.orders == [("SPY", -5)] and pb.swing_holdings() == {}
    day = fresh(shares=5)                        # the account no longer has the shares: record it, send nothing
    clear(day)
    b = DayBroker(d, day, {})
    assert "fewer" in sw.run(b, cfg, "bounce-spy") and not b.orders and pb.swing_holdings() == {}
    day = fresh()                                # not cleared and flat: nothing, and not marked as decided
    b = DayBroker(d, day, {})
    assert "not cleared" in sw.run(b, cfg, "bounce-spy") and not b.orders and not Path("state/swing_bounce-spy.json").exists()
    for kw, word in ((dict(closes_at=None), "closed"), (dict(closes_at=13), "early close"), (dict(start="16:05"), "too late")):
        day = fresh(shares=5)
        clear(day)
        b = DayBroker(d, day, {"SPY": 5}, **kw)
        assert word in sw.run(b, cfg, "bounce-spy") and not b.orders and pb.swing_holdings() == {"SPY": 5}, word
    assert sw.decide([10, 9.5], [10.2, 9.8], 9.0, False) == "buy" and sw.decide([10, 10.5], [10.2, 10.7], 11.0, False) is None
    assert sw.decide([1], [10.0], 10.01, True) == "sell" and sw.decide([1], [10.0], 10.0, True) is None

    # 3. The record the close-out goes by. Anything odd means "keep nothing".
    def holdings(**files):
        os.chdir(tempfile.mkdtemp())
        Path("state").mkdir()
        for name, body in files.items():
            Path(f"state/{name}.json").write_text(body if isinstance(body, str) else json.dumps(body))
        return pb.swing_holdings()
    ok = dict(symbol="SPY", shares=7)
    assert holdings() == {} and holdings(**{"swing_bounce-spy": ok}) == {"SPY": 7}
    assert holdings(**{"swing_bounce-spy": dict(symbol="SPY", shares=0)}) == {}
    assert holdings(**{"swing_bounce-spy": ok, "swing_bounce-qqq": dict(symbol="QQQ", shares=3)}) == {"SPY": 7, "QQQ": 3}
    for bad in ("{not json", dict(symbol="QQQ", shares=7), dict(symbol="SPY", shares="7"), dict(symbol="SPY", shares=-1),
                dict(symbol="SPY", shares=True), dict(symbol="SPY", shares=2.5)):
        assert holdings(**{"swing_bounce-spy": bad}) is None, bad
    assert holdings(**{"swing_other": ok}) is None, "an unknown elf may not keep shares"
    assert holdings(**{"swing_bounce-spy": ok, "swing_bounce-qqq": "{oops"}) is None

    # 4. The close-out itself.
    class Acct:
        def __init__(self):
            self.calls = []

        def option_positions(self):
            return []

        def close_all(self):
            self.calls.append("all")

        def close_options(self):
            self.calls.append("options")

        def close_all_except(self, keep):
            self.calls.append(("except", dict(keep)))
            return dict(keep)
    for files, expect in (({}, ["all"]), ({"swing_bounce-spy": "{oops"}, ["all"]),
                          ({"swing_bounce-spy": dict(symbol="SPY", shares=0)}, ["all"]),
                          ({"swing_bounce-spy": ok}, [("except", {"SPY": 7})])):
        holdings(**files)
        Path("state/open_range-spy.json").write_text("{}")
        a = Acct()
        pb.flatten(a)
        assert a.calls == expect and not Path("state/open_range-spy.json").exists(), (files, a.calls)
    a = Acct()
    pb.flatten(a, options_only=True)
    assert a.calls == ["options"]

    # 5. What the broker is told to do: every option, every short and every other share goes; only the excess
    #    above the recorded shares is sold.
    log = []
    pos = lambda s, q, side="long": NS(symbol=s, qty=str(q), side=f"PositionSide.{side.upper()}")
    trading = NS(cancel_orders=lambda: log.append("cancel"), close_position=lambda s: log.append(("close", s)),
                 get_all_positions=lambda: [pos("SPY", 12), pos("QQQ", 3), pos("IWM", 5, "short"), pos("SPY270104P00600000", 1),
                                            pos("TSLA", 2)])
    br = pb.AlpacaBroker.__new__(pb.AlpacaBroker)
    br.trading = trading
    br._market = lambda s, q: log.append(("market", s, q)) or 1.0
    left = br.close_all_except({"SPY": 7})
    assert log[0] == "cancel" and left == {"SPY": 7}
    assert set(log[1:]) == {("market", "SPY", -5), ("close", "QQQ"), ("close", "IWM"), ("close", "SPY270104P00600000"), ("close", "TSLA")}
    log.clear()
    trading.get_all_positions = lambda: [pos("SPY", 4), pos("SPY", 7, "short")]
    assert br.close_all_except({"SPY": 7}) == {"SPY": 4} and ("close", "SPY") in log and ("market", "SPY", -5) not in log

    # 6. The audit: open positions must equal the record exactly, and overnight orders are counted one by one.
    v = audit.positions_verdict
    assert v({}, {}) == [] and v({"SPY": 7}, {"SPY": 7}) == []
    assert v({"SPY": 8}, {"SPY": 7}) and v({"SPY": 7}, {}) and v({}, {"SPY": 7}) and v({"SPY": 7, "QQQ": 1}, {"SPY": 7})
    assert v({"SPY": -7}, {"SPY": 7}) and v({}, None) and v({"SPY": 7}, None)
    orders = [dict(symbol="SPY", filled=10.0), dict(symbol="SPY", filled=10.0), dict(symbol="SPY", filled=7.0)]
    day_trades = [dict(symbol="SPY", side="long", contracts="10", bot="range-spy")]
    assert [r[3] for r in audit.reconcile(orders, day_trades, {"SPY": 7.0})] == ["matches"]
    assert [r[3] for r in audit.reconcile(orders, day_trades)] == ["quantities differ"]
    assert [r[3] for r in audit.reconcile(orders[:2], day_trades, {})] == ["matches"]
    os.chdir(tempfile.mkdtemp())
    pb._append(pb.SWING_ORDERS, pb.SWING_FIELDS, dict(date="2027-01-04", time="15:55:02", bot="bounce-spy", symbol="SPY", qty=7, price=1, kind="entry"))
    pb._append(pb.SWING_ORDERS, pb.SWING_FIELDS, dict(date="2027-01-06", time="15:55:02", bot="bounce-spy", symbol="SPY", qty=-7, price=1, kind="exit"))
    assert audit.swing_orders("2027-01-06") == {"SPY": 7.0} and audit.swing_orders("2027-01-05") == {}
    os.chdir(home)
    print(f"OK: bounce elf matches batch22.rsi_bounce on {len(trades)} trades across {len(days) - 35} sessions, one order at 15:55, "
          f"restarts and double runs safe; close-out keeps only recorded shares and keeps nothing if a record is unreadable; "
          f"audit fails on any difference.")


if __name__ == "__main__":
    main()
