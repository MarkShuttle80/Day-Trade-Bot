"""Keep five-minute prices for London-listed funds, so UK day rules can be tested one day.

    python -u record_uk.py

The free source keeps only the last 60 days of five-minute prices, and a UK day rule cannot be judged on daily
opens (uk_open_probe.py: the first print of the day sits 10 to 20 bps from the price five minutes later). This adds
each run's days to data_uk/<fund>.csv and never rewrites a day already saved. About a year of sessions is the least
that a rule could be developed on. Nothing here trades.
"""
from pathlib import Path

import pandas as pd

from uk_open_probe import five_minute

FUNDS = ("ISF.L", "MIDD.L", "VUKE.L", "IUSA.L", "EQQQ.L")


def merge(old, new):
    """Rows of `new` for days not already in `old`, added to `old`. Today's part-day is left for a later run."""
    have = set(old.index.date) if len(old) else set()
    last = max(new.index.date)
    add = new[[d not in have and d != last for d in new.index.date]]
    return pd.concat([old, add]).sort_index() if len(add) else old


def main():
    Path("data_uk").mkdir(exist_ok=True)
    for sym in FUNDS:
        f = Path("data_uk") / f"{sym.replace('.', '_')}.csv"
        try:
            new = five_minute(sym)
        except Exception as e:
            print(f"{sym}: not reached ({type(e).__name__} {str(e)[:80]})", flush=True)
            continue
        old = pd.read_csv(f, index_col=0) if f.exists() else pd.DataFrame()
        if len(old):
            old.index = pd.to_datetime(old.index, utc=True).tz_convert("Europe/London")
        out = merge(old, new)
        out.to_csv(f)
        print(f"{sym}: {len(set(out.index.date))} days saved ({len(set(out.index.date)) - (len(set(old.index.date)) if len(old) else 0)} new)", flush=True)


if __name__ == "__main__":
    main()
