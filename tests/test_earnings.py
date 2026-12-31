"""Checks the earnings-day rule on hand-made data. Run: python tests/test_earnings.py"""
import sys
from datetime import date, datetime
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from earnings_day import COST, day_trade, reaction_day

DAYS = [date(2025, 5, 1), date(2025, 5, 2), date(2025, 5, 5)]   # Thursday, Friday, Monday
S = dict(list=DAYS, set=set(DAYS))


def day(first, second, last):
    idx = pd.date_range("2025-05-02 09:30", periods=78, freq="5min", tz="America/New_York")
    o = np.concatenate([[first], np.linspace(second, last, 77)])
    return pd.DataFrame(dict(open=o, high=o, low=o, close=o, volume=1.0), index=idx)


assert reaction_day(datetime(2025, 5, 2, 7, 0), S) == date(2025, 5, 2)      # before the open: today
assert reaction_day(datetime(2025, 5, 1, 16, 5), S) == date(2025, 5, 2)     # after the close: tomorrow
assert reaction_day(datetime(2025, 5, 2, 16, 0), S) == date(2025, 5, 5)     # Friday evening: Monday
assert reaction_day(datetime(2025, 5, 3, 12, 0), S) == date(2025, 5, 5)     # weekend noon: Monday
assert reaction_day(datetime(2025, 5, 2, 11, 0), S) is None                 # mid-session: skipped
assert reaction_day(datetime(2025, 5, 5, 17, 0), S) is None                 # nothing left in the period
gap, ret, side = day_trade(day(103, 104, 106), 100)
assert side == 1 and abs(gap - 0.03) < 1e-12 and abs(ret - (106 / 104 - 1 - COST)) < 1e-12
gap, ret, side = day_trade(day(96, 95, 97), 100)
assert side == -1 and abs(ret - (-(97 / 95 - 1) - COST)) < 1e-12
assert day_trade(day(101, 104, 106), 100) is None                           # gap too small
assert day_trade(day(103, 104, 106).iloc[:60], 100) is None                 # bars missing
print("OK: reaction days, entry, exit and cost are as declared.")
