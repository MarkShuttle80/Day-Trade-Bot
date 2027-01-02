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
        self.trading = NS(get_all_positions=self.positions)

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
    assert len(alerts) == 2 and all("QQQ" in a for a in alerts), alerts
    assert "holds 2 QQQ" in alerts[0] and "add up to 12" in alerts[0] and "holds 0 QQQ" in alerts[1]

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
    os.chdir(home)
    print("floor watch checks passed")


if __name__ == "__main__":
    main()
