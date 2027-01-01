"""Keeps a daily copy of open option contracts by strike for SPY and QQQ, which Alpaca only shows for today.
First step for queue item "option hedging into the close": data gathering, no rule, no orders, no attempt.

    python record_oi.py --out results/oi

One small file a day: symbol, expiry, side, strike, open interest and the date it refers to, for expiries in the next
seven days. Exchanges publish the count once a day, so the time of day it is read does not matter.
"""
import argparse
import os
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

SYMBOLS = ("SPY", "QQQ")


def tidy(contracts, sym):
    """Rows for contracts with a known, non-zero count."""
    return [dict(symbol=sym, expiry=str(c.expiration_date), side=getattr(c.type, "value", c.type)[0].upper(),
                 strike=float(c.strike_price), open_interest=int(float(c.open_interest)), as_of=str(c.open_interest_date))
            for c in contracts if c.open_interest not in (None, "") and float(c.open_interest) > 0]


def main():
    from alpaca.trading.client import TradingClient
    from alpaca.trading.requests import GetOptionContractsRequest
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="results/oi")
    a = p.parse_args()
    tc = TradingClient(os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"], paper=True)
    rows = []
    for s in SYMBOLS:
        token, seen = None, 0
        while True:
            r = tc.get_option_contracts(GetOptionContractsRequest(
                underlying_symbols=[s], expiration_date_gte=date.today(), expiration_date_lte=date.today() + timedelta(days=7),
                limit=1000, page_token=token))
            seen += len(r.option_contracts or [])
            rows += tidy(r.option_contracts or [], s)
            token = r.next_page_token
            if not token:
                break
        print(f"{s}: {seen} contracts listed")
    assert rows, "no open interest came back"
    df = pd.DataFrame(rows).sort_values(["symbol", "expiry", "side", "strike"])
    print(df.groupby(["symbol", "expiry", "side"]).open_interest.agg(["count", "sum"]), Counter(df.as_of))
    Path(a.out).mkdir(parents=True, exist_ok=True)
    df.to_csv(Path(a.out) / f"{max(df.as_of)}.csv", index=False)   # named for the day counted, so a repeat overwrites itself


if __name__ == "__main__":
    main()
