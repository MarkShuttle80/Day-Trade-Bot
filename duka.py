"""One-minute prices for sterling and the UK 100 index from a Swiss bank's public data feed (Dukascopy): one small
file a day, back many years, free. These are BID prices of its own market, so a spread is charged in the tests.

    from duka import minutes
    df = minutes("GBPUSD", date(2016, 1, 4), date(2025, 12, 26))     # index: London time; open, high, low, close
"""
import lzma
import struct
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone

import pandas as pd

ROW = struct.Struct(">5if")          # seconds from midnight UTC, open, close, low, high, volume


def parse(body, day):
    """[(UTC timestamp, open, high, low, close)] from one day's file. Prices are integers in the feed's own points."""
    if not body:
        return []
    raw = lzma.decompress(body)
    out = []
    for secs, o, c, lo, hi, vol in ROW.iter_unpack(raw[:len(raw) // ROW.size * ROW.size]):
        out.append((datetime(day.year, day.month, day.day, tzinfo=timezone.utc) + timedelta(seconds=secs), o, hi, lo, c))
    return out


WHY = {}                                          # reasons files could not be fetched, for the log


def one_day(pair, day):
    url = f"https://datafeed.dukascopy.com/datafeed/{pair}/{day.year}/{day.month - 1:02d}/{day.day:02d}/BID_candles_min_1.bi5"
    why = "?"
    for n in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=20) as r:
                raw = r.read()
            if not raw:
                return []                         # a day the market was shut is an empty file, not a fault
            return parse(raw, day)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return []
            why = f"HTTP {e.code}"
            time.sleep(1 + 2 * n)
        except Exception as e:
            why = type(e).__name__
            time.sleep(1 + 2 * n)
    WHY[why] = WHY.get(why, 0) + 1
    return None                                   # could not be fetched: the caller counts these


def year_of_minutes(pair, year, first, last, threads, cache):
    """One calendar year of rows, from the cache folder if it is there, else fetched and saved."""
    import pickle
    from pathlib import Path
    f = Path(cache) / f"{pair}_{year}.pkl" if cache else None
    a, b = max(first, date(year, 1, 1)), min(last, date(year, 12, 31))
    if f and f.exists():
        got = pickle.loads(f.read_bytes())
        if got.get("first") == a and got.get("last") == b:
            print(f"{pair} {year}: from the cache, {len(got['rows'])} minutes", flush=True)
            return got["rows"], 0
    days = [a + timedelta(days=k) for k in range((b - a).days + 1)]
    days = [x for x in days if x.weekday() < 5]            # the rules here use Monday to Friday, London daytime
    t0 = time.time()
    with ThreadPoolExecutor(threads) as ex:
        res = list(ex.map(lambda x: one_day(pair, x), days))
    failed = sum(g is None for g in res)
    rows = [r for g in res if g for r in g]
    print(f"{pair} {year}: {len(rows)} minutes from {len(days)} files in {time.time() - t0:.0f}s, {failed} not fetched {dict(WHY) if failed else ''}", flush=True)
    if f and failed == 0:
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(pickle.dumps(dict(first=a, last=b, rows=rows)))
    return rows, failed


def minutes(pair, first, last, threads=16, cache="data_cache"):
    rows, failed, n_days = [], 0, (last - first).days + 1
    for year in range(first.year, last.year + 1):
        r, f = year_of_minutes(pair, year, first, last, threads, cache)
        rows += r
        failed += f
    df = pd.DataFrame(rows, columns=["t", "open", "high", "low", "close"]).set_index("t").sort_index()
    df = df[(df["high"] >= df[["open", "close"]].max(axis=1)) & (df["low"] <= df[["open", "close"]].min(axis=1)) & (df["low"] > 0)]
    df.index = df.index.tz_convert("Europe/London")
    print(f"{pair}: {len(df)} minutes on {len(set(df.index.date))} days, {first} to {last}; {failed} daily files could not be fetched", flush=True)
    if failed > n_days * 5 / 7 * 0.02:            # 2% of the weekdays asked for
        raise SystemExit(f"{pair}: too many missing files ({failed}) to trust the history")
    return df.astype(float)


def bars(df, rule):
    """Resample minutes to `rule` bars (for example '5min'), labelled by their start, in London time."""
    g = df.resample(rule, label="left", closed="left")
    return pd.DataFrame(dict(open=g["open"].first(), high=g["high"].max(), low=g["low"].min(), close=g["close"].last())).dropna()
