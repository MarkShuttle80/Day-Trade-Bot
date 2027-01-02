"""What free intraday history exists for UK indices and sterling? A data check, not a test.

    python -u uk_data_probe.py
"""
import json
import urllib.request
from datetime import datetime, timezone


def get(url, raw=False):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        body = r.read()
    return body if raw else json.loads(body.decode())


def main():
    for sym in ("%5EFTSE", "%5EFTMC", "GBPUSD%3DX", "EURGBP%3DX", "ISF.L", "MIDD.L"):
        for interval, rng in (("1h", "730d"), ("30m", "60d"), ("15m", "60d")):
            try:
                x = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range={rng}&interval={interval}")["chart"]["result"][0]
                ts = x["timestamp"]
                c = [v for v in x["indicators"]["quote"][0]["close"] if v is not None]
                days = len({datetime.fromtimestamp(t, timezone.utc).date() for t in ts})
                print(f"{sym} {interval}: {len(c)} bars over {days} days, {datetime.fromtimestamp(ts[0], timezone.utc):%Y-%m-%d} to "
                      f"{datetime.fromtimestamp(ts[-1], timezone.utc):%Y-%m-%d}, about {len(c) / max(days, 1):.1f} a day", flush=True)
            except Exception as e:
                print(f"{sym} {interval}: not available ({type(e).__name__} {str(e)[:70]})", flush=True)
    # One-minute candles by day, published by a Swiss bank's data feed: one small file a day, back many years.
    for pair, y, m, d in (("GBPUSD", 2015, 5, 12), ("GBPUSD", 2024, 5, 12), ("EURGBP", 2020, 2, 10), ("GBRIDXGBP", 2024, 5, 12)):
        url = f"https://datafeed.dukascopy.com/datafeed/{pair}/{y}/{m:02d}/{d:02d}/BID_candles_min_1.bi5"
        try:
            body = get(url, raw=True)
            print(f"{pair} {y}-{m + 1:02d}-{d:02d} one-minute file: {len(body)} bytes", flush=True)
        except Exception as e:
            print(f"{pair} {y}-{m + 1:02d}-{d:02d} one-minute file: not available ({type(e).__name__} {str(e)[:70]})", flush=True)


if __name__ == "__main__":
    main()
