"""Probe, 2 January 2027 (second version): why a third of the daily files for the UK 100 would not download.

Fetches 40 consecutive calendar days one at a time, then the same 40 with 16 at once, and prints for each the day of
the week, the HTTP status or error, the size and the time taken. No prices are kept and nothing is tested.

    python -u uk_data_probe.py
"""
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta


def one(pair, day, timeout=20):
    url = f"https://datafeed.dukascopy.com/datafeed/{pair}/{day.year}/{day.month - 1:02d}/{day.day:02d}/BID_candles_min_1.bi5"
    t0 = time.time()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            what = f"{r.status} {len(r.read())} bytes"
    except urllib.error.HTTPError as e:
        what = f"HTTP {e.code}"
    except Exception as e:
        what = f"{type(e).__name__} {str(e)[:50]}"
    return f"{day} {day.strftime('%a')} {what} in {time.time() - t0:.1f}s"


def main():
    days = [date(2016, 3, 14) + timedelta(days=k) for k in range(40)]          # includes Easter 2016
    for pair in ("GBRIDXGBP", "GBPUSD"):
        print(f"--- {pair}, one at a time", flush=True)
        for d in days:
            print(one(pair, d), flush=True)
        t0 = time.time()
        with ThreadPoolExecutor(16) as ex:
            res = list(ex.map(lambda d: one(pair, d), days))
        print(f"--- {pair}, 16 at once, {time.time() - t0:.0f}s in all", flush=True)
        for r in res:
            print(r, flush=True)


if __name__ == "__main__":
    main()
