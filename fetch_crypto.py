"""Download hourly bitcoin bars from Alpaca into data/BTCUSD_1h.csv (timestamp is the bar's start, UTC).

    python fetch_crypto.py --start 2016-01-01

Alpaca's crypto history needs no subscription. It starts later than 2016; the script saves whatever exists.
"""
import argparse
import os
from datetime import datetime, timezone
from pathlib import Path

from alpaca.data.historical import CryptoHistoricalDataClient
from alpaca.data.requests import CryptoBarsRequest
from alpaca.data.timeframe import TimeFrame


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--start", default="2016-01-01")
    p.add_argument("--out", default="data")
    p.add_argument("--symbol", default="BTC/USD")
    a = p.parse_args()
    client = CryptoHistoricalDataClient(os.environ.get("ALPACA_API_KEY"), os.environ.get("ALPACA_SECRET_KEY"))
    req = CryptoBarsRequest(symbol_or_symbols=a.symbol, timeframe=TimeFrame.Hour,
                            start=datetime.fromisoformat(a.start).replace(tzinfo=timezone.utc))
    df = client.get_crypto_bars(req).df.droplevel(0).reset_index()
    df = df[["timestamp", "open", "high", "low", "close", "volume"]]
    Path(a.out).mkdir(exist_ok=True)
    name = a.symbol.replace("/", "") + "_1h.csv"
    df.to_csv(Path(a.out) / name, index=False)
    print(f"{a.symbol}: {len(df)} hourly bars, {df.timestamp.iloc[0]} to {df.timestamp.iloc[-1]}")


if __name__ == "__main__":
    main()
