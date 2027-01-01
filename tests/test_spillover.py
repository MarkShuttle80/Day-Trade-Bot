"""Checks on the earnings spillover rule, on made-up events and prices.

    python tests/test_spillover.py
"""
import sys
from datetime import date
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import spillover as sp  # noqa: E402


def main():
    days = [d.date() for d in pd.bdate_range("2024-01-02", periods=80)]
    groups = {"g": ["A", "B", "C", "D"], "h": ["X", "Y"]}
    reaction = {"A": {days[10]}, "B": {days[11], days[40]}, "C": {days[30]}, "D": {days[40]}, "X": {days[10]}, "Y": {days[50]}}
    gaps = {("A", days[10]): 0.05, ("B", days[11]): 0.01, ("B", days[40]): -0.04, ("D", days[40]): 0.06,
            ("C", days[30]): -0.031, ("X", days[10]): 0.029, ("Y", days[50]): -0.08}
    ev = sp.events(reaction, gaps, days, groups)
    got = {(d, g): (s, tuple(r)) for d, g, s, r in ev}
    # A reports and jumps: B reported the next day, so B is left out; C and D trade up with A
    assert got[(days[10], "g")] == (1, ("C", "D")), got.get((days[10], "g"))
    # C falls 3.1%: rivals A, B, D all quiet, trade down
    assert got[(days[30], "g")] == (-1, ("A", "B", "D"))
    # B and D report the same day and disagree: the group is skipped
    assert (days[40], "g") not in got
    # B's 1% and X's 2.9% are below the bar
    assert (days[11], "g") not in got and (days[10], "h") not in got
    assert got[(days[50], "h")] == (-1, ("X",))
    assert len(ev) == 3
    # a reporter is never its own rival, and a gap from a later day changes nothing earlier
    assert all(t not in r for (d, g), (s, r) in got.items() for t in reaction if d in reaction[t] and t in groups[g])
    later = {**gaps, ("A", days[70]): 0.5}
    assert sp.events(reaction, later, days, groups) == ev

    fq = sp.first_of_quarter(ev + [(days[12], "g", 1, ["C"])])
    assert [(d, g) for d, g, _, _ in fq] == [(days[10], "g"), (days[50], "h")], fq
    assert [(d, g) for d, g, _, _ in sp.first_of_quarter([(date(2024, 3, 28), "g", 1, ["C"]), (date(2024, 4, 2), "g", 1, ["C"])])] \
        == [(date(2024, 3, 28), "g"), (date(2024, 4, 2), "g")]

    idx = pd.date_range("2024-01-16 09:30", periods=78, freq="5min", tz=sp.ed.NY)
    g = pd.DataFrame(dict(open=[100 + 0.1 * k for k in range(78)]), index=idx)
    assert abs(sp.rival_move(g, 1) - (107.7 / 100.1 - 1)) < 1e-12 and abs(sp.rival_move(g, -1) + (107.7 / 100.1 - 1)) < 1e-12
    assert sp.rival_move(g.iloc[:40], 1) is None

    tr = pd.DataFrame([(days[10], "C", "g", 0.01), (days[10], "D", "g", 0.03), (days[30], "A", "g", -0.01),
                       (days[31], "A", "g", 0.0), (days[32], "A", "g", 0.0), (days[33], "A", "g", 0.0), (days[34], "A", "g", 0.0)],
                      columns=["date", "ticker", "group", "ret"])
    s = sp.summarise(tr, days[60], "x", cost=0.0006)
    assert s["dev"]["n"] == 6 and abs(s["dev"]["mean_bps"] - round(((0.02 - 0.0006) + (-0.01 - 0.0006) - 4 * 0.0006) / 6 * 1e4, 2)) < 0.011
    import json
    json.dumps(s)
    print("OK: rivals exclude companies reporting within two sessions, disagreeing reporters are skipped, the 3% bar "
          "holds, first-of-quarter keeps one event a group, each day's trades share the pot.")


if __name__ == "__main__":
    main()
