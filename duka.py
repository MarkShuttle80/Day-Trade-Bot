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
BLOCKED = {"run": 0}                              # refusals in a row; the feed answers 503 when asked too fast


def one_day(pair, day):
    """Rows for one day, [] for a day with no file, None if it could not be fetched this time."""
    url = f"https://datafeed.dukascopy.com/datafeed/{pair}/{day.year}/{day.month - 1:02d}/{day.day:02d}/BID_candles_min_1.bi5"
    why = "?"
    for n in range(3):
        if BLOCKED["run"] >= 40:
            return None                           # the feed is refusing us: stop asking, keep what we have
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                raw = r.read()
            BLOCKED["run"] = 0
            time.sleep(0.5)
            return parse(raw, day)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                BLOCKED["run"] = 0
                return []
            why = f"HTTP {e.code}"
        except Exception as e:
            why = type(e).__name__
        BLOCKED["run"] += 1
        time.sleep(15 * (n + 1))                  # asked too fast: wait, do not hammer
    WHY[why] = WHY.get(why, 0) + 1
    return None


def year_of_minutes(pair, year, first, last, threads, cache):
    """One calendar year of rows. Every day fetched is kept in the cache folder, so a later run only asks for what is missing."""
    import pickle
    from pathlib import Path
    f = Path(cache) / f"{pair}_{year}.pkl" if cache else None
    a, b = max(first, date(year, 1, 1)), min(last, date(year, 12, 31))
    got = {}
    if f and f.exists():
        old = pickle.loads(f.read_bytes())
        got = old if isinstance(old, dict) and "rows" not in old else {}
    days = [a + timedelta(days=k) for k in range((b - a).days + 1)]
    days = [x for x in days if x.weekday() < 5]            # the rules here use Monday to Friday, London daytime
    todo = [x for x in days if x not in got]
    t0 = time.time()
    if todo:
        with ThreadPoolExecutor(threads) as ex:
            for x, g in zip(todo, ex.map(lambda x: one_day(pair, x), todo)):
                if g is not None:
                    got[x] = g
        if f:
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(pickle.dumps(got))
    failed = sum(x not in got for x in days)
    rows = [r for x in days for r in got.get(x, [])]
    print(f"{pair} {year}: {len(rows)} minutes, {len(days) - len(todo)} days from the cache, {len(todo)} asked for in {time.time() - t0:.0f}s, {failed} still missing {dict(WHY) if failed else ''}", flush=True)
    return rows, failed


def minutes(pair, first, last, threads=2, cache="data_cache"):
    rows, failed, n_days = [], 0, (last - first).days + 1
    for year in range(first.year, last.year + 1):
        r, f = year_of_minutes(pair, year, first, last, threads, cache)
        rows += r
        failed += f
    if failed > n_days * 5 / 7 * 0.02:            # 2% of the weekdays asked for
        raise SystemExit(f"{pair}: {failed} daily files still missing; what was fetched is kept, run again to carry on")
    df = pd.DataFrame(rows, columns=["t", "open", "high", "low", "close"]).set_index("t").sort_index()
    df = df[(df["high"] >= df[["open", "close"]].max(axis=1)) & (df["low"] <= df[["open", "close"]].min(axis=1)) & (df["low"] > 0)]
    df.index = df.index.tz_convert("Europe/London")
    print(f"{pair}: {len(df)} minutes on {len(set(df.index.date))} days, {first} to {last}; {failed} daily files missing", flush=True)
    return df.astype(float)


def bars(df, rule):
    """Resample minutes to `rule` bars (for example '5min'), labelled by their start, in London time."""
    g = df.resample(rule, label="left", closed="left")
    return pd.DataFrame(dict(open=g["open"].first(), high=g["high"].max(), low=g["low"].min(), close=g["close"].last())).dropna()
