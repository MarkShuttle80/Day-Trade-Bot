"""Checks on the floor watch, with a made-up account.

    python tests/test_floor_watch.py
"""
import json
import os
import sys
import tempfile
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace as NS
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import floor_watch as fw  # noqa: E402

NY = ZoneInfo("America/New_York")


class Broker:
    def __init__(self, script):
        self.t = datetime(2027, 1, 4, 10, 0, tzinfo=NY)
        self.script, self.k = script, 0
        self.day = 0.0
        self.trading = NS(get_all_positions=self.positions, get_account=lambda: NS(equity=str(100000 + self.day), last_equity="100000"))

    def now(self):
        return self.t

    def sleep(self, s):
        self.t += timedelta(seconds=s)
        self.k += 1
        for step in self.script.get(self.k, []):
            step()

    def session(self):
        return self.t.replace(hour=9, minute=30), self.t.replace(hour=16, minute=0)

    def positions(self):
        return [NS(symbol=s, qty=str(abs(q)), side="PositionSide.SHORT" if q < 0 else "PositionSide.LONG") for s, q in self.acct.items() if q]


def card(bot, sym, side, n, strike=0):
    Path("state").mkdir(exist_ok=True)
    Path(f"state/open_{bot}.json").write_text(json.dumps(dict(symbol=sym, label=side, contracts=n, strike=strike)))


def main():
    home = os.getcwd()
    os.chdir(tempfile.mkdtemp())
    # Records: three elves on QQQ (long 10, short 4, and a swing holding of 6), one on SPY, one option trade.
    card("noise-qqq", "QQQ", "long", 10)
    card("range-qqq", "QQQ", "short", 4)
    card("range-spy", "SPY", "short", 5)
    card("spread-put-spy", "SPY", "put spread", 1, strike=600)
    Path("state/swing_bounce-qqq.json").write_text(json.dumps(dict(symbol="QQQ", shares=6)))
    want, holders, bad = fw.recorded()
    assert want == {"QQQ": 12.0, "SPY": -5.0} and holders == 4 and not bad
    assert fw.differences(want, {"QQQ": 12.0, "SPY": -5.0}) == {}
    assert fw.differences(want, {"QQQ": 12.0}) == {"SPY": (-5.0, 0.0)}
    assert fw.differences({}, {"IWM": 3.0}) == {"IWM": (0.0, 3.0)}

    # A clean hour: nothing reported. Options at the broker are ignored.
    said, alerts = [], []
    b = Broker({})
    b.acct = {"QQQ": 12, "SPY": -5, "SPY270104P00600000": 1}
    out = fw.watch(b, "11:00", say=said.append, alert=alerts.append)
    assert out == dict(checks=12, differences_reported=0) and not alerts and all("matches" in x for x in said)

    # A difference that lasts one check only (a fill a few seconds ahead of its record) is not reported.
    # One that lasts two checks is reported once, not every five minutes. When it clears and returns, it is reported again.
    said, alerts = [], []
    b = Broker({2: [lambda: b.acct.update(SPY=-9)], 3: [lambda: b.acct.update(SPY=-5)],
                5: [lambda: b.acct.update(QQQ=2)], 9: [lambda: b.acct.update(QQQ=12)], 10: [lambda: b.acct.update(QQQ=0)]})
    b.acct = {"QQQ": 12, "SPY": -5}
    out = fw.watch(b, "11:00", say=said.append, alert=alerts.append)
    assert len(alerts) == 3 and all("QQQ" in a for a in alerts), alerts
    assert "holds 2 QQQ" in alerts[0] and "add up to 12" in alerts[0] and "holds 0 QQQ" in alerts[2]
    assert "halted for new trades" in alerts[1] and "3 checks running" in alerts[1], "a third check running must halt new trades, once"

    # A swing record that cannot be read is said, and the watch keeps going. A broker fault does not stop it either.
    Path("state/swing_bounce-qqq.json").write_text("{oops")
    said, alerts = [], []
    b = Broker({})
    b.acct = {"QQQ": 6, "SPY": -5}
    calls = {"n": 0}

    def flaky():
        calls["n"] += 1
        if calls["n"] == 3:
            raise RuntimeError("timeout")
        return Broker.positions(b)
    b.trading = NS(get_all_positions=flaky)
    out = fw.watch(b, "10:30", say=said.append, alert=alerts.append)
    assert out["checks"] == 5 and any("could not read a swing record" in x for x in said) and any("could not check" in x for x in said)
    # Rule 21. Nothing above wrote a halt: two checks alert, three halt. The QQQ case above stood four checks.
    import paper_bot as pb
    assert pb.halted("2027-01-04") and "QQQ" in pb.halted("2027-01-04") and pb.halted("2027-01-05") is None
    pb.HALT_FILE.unlink()
    Path("state/swing_bounce-qqq.json").write_text(json.dumps(dict(symbol="QQQ", shares=6)))
    Path("state/today.json").write_text(json.dumps(dict(checked="2027-01-04 13:20 UTC", allowed=["noise-qqq", "range-qqq", "range-spy", "bounce-qqq"])))
    base = fw.money_at_work()
    assert base > 10000
    # Down 1.9% of the money at work: no halt. Down 2%: halt once, with one alert, and the elves' check sees it.
    said, alerts = [], []
    b = Broker({2: [lambda: setattr(b, "day", -0.019 * base)], 4: [lambda: setattr(b, "day", -0.0201 * base)]})
    b.acct = {"QQQ": 12, "SPY": -5}
    b.trading = NS(get_all_positions=b.positions, get_account=lambda: NS(equity=str(100000 + b.day), last_equity="100000"))
    fw.watch(b, "10:15", say=said.append, alert=alerts.append)
    assert not alerts and pb.halted("2027-01-04") is None
    fw.watch(b, "11:00", say=said.append, alert=alerts.append)
    assert len(alerts) == 1 and "2%" in alerts[0] and "Open trades run on" in alerts[0] and pb.halted("2027-01-04")
    # A fault reading the account's result does not stop the position check or halt anything.
    pb.HALT_FILE.unlink()
    b = Broker({})
    b.acct = {"QQQ": 12, "SPY": -5}
    b.trading = NS(get_all_positions=b.positions, get_account=lambda: 1 / 0)
    said, alerts = [], []
    out = fw.watch(b, "10:30", say=said.append, alert=alerts.append)
    assert out["checks"] == 6 and not alerts and pb.halted("2027-01-04") is None and any("matches" in x for x in said)
    # An unreadable halt file is no halt; yesterday's halt is no halt.
    pb.HALT_FILE.write_text("{oops")
    assert pb.halted("2027-01-04") is None
    pb.halt_new("test", "2027-01-03")
    assert pb.halted("2027-01-04") is None and pb.halted("2027-01-03") == "test"
    os.chdir(home)
    print("floor watch checks passed")


if __name__ == "__main__":
    main()
