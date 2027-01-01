"""Twenty-third research batch, 1 January 2027 (evening). Declared in research/log.md before running.

K. Same-day pinning on SPY and QQQ, from real option volume by strike since February 2024 (1 bp).
C. Weak closes (internal bar strength) in 13 country funds, one-day exit and upper-half exit (4 bp), and on IWM (1 bp).
Diagnostic: the swing rules that passed, decided and filled at 15:55 instead of the 16:00 close.

Develop and validate only: every request to the data feed ends before 29 December 2025.

    python -u batch23.py --out results
"""
import argparse
import json
import os
import time
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

import paper_bot as pb
from batch12 import report, stats
from batch19 import fetch
from batch22 import daily, ibs_bounce, rsi_bounce

NY = ZoneInfo("America/New_York")
LOCKBOX_START = date(2025, 12, 29)
OPTIONS_FROM = date(2024, 2, 5)
COUNTRIES = ("EWJ", "EWH", "FXI", "EWU", "EWG", "EWQ", "EWP", "EWA", "EPI", "EWD", "EWS", "EWI", "EWY")
NEAR, LEAST = 0.01, 0.001          # strikes within 1% of the price; no trade closer than 0.10%
LOW = 0.10


# ------------------------------------------------------------ K. pinning
def strikes_near(price, near=NEAR):
    """Whole-dollar strikes within `near` of the price."""
    return [k for k in range(int(np.floor(price * (1 - near))), int(np.ceil(price * (1 + near))) + 1) if abs(k / price - 1) <= near + 1e-9]


def busiest(volume):
    """{strike: contracts} -> the busiest strike, or None if nothing traded. A tie goes to the lower strike."""
    vol = {k: v for k, v in volume.items() if v > 0}
    return min(vol, key=lambda k: (-vol[k], k)) if vol else None


def pin_trade(g, strike):
    """One day of 5-minute bars (start-stamped). Decide on the price at 12:00, in at 12:05's open, towards `strike`; out at the
    strike when a bar touches it, otherwise at 15:30. Returns (return before costs, how) or None for no trade."""
    t = g.index.strftime("%H:%M")
    before, after = g[t < "12:00"], g[(t >= "12:05") & (t < "15:30")]
    if before.empty or after.empty or strike is None:
        return None
    seen, entry = float(before["close"].iloc[-1]), float(after["open"].iloc[0])
    if abs(strike / seen - 1) < LEAST:
        return None
    side = 1 if strike > seen else -1
    if (strike - entry) * side <= 0:          # it reached the strike in the five minutes before the order: nothing to trade
        return None
    hit = after["high"] >= strike if side == 1 else after["low"] <= strike
    px, how = (float(strike), "strike") if hit.any() else (float(after["close"].iloc[-1]), "time")
    return side * (px / entry - 1), how


def pin_days(bars, volume_of):
    """volume_of(day, strikes) -> {strike: contracts traded 09:30 to 12:00} or None."""
    rows, skips = [], {}
    for d, g in bars.groupby(bars.index.date):
        if not OPTIONS_FROM <= d < LOCKBOX_START or len(g) < 78:
            continue
        noon = g[g.index.strftime("%H:%M") < "12:00"]
        seen = float(noon["close"].iloc[-1])
        vol = volume_of(d, strikes_near(seen))
        k = busiest(vol) if vol else None
        if k is None:
            skips["no option volume"] = skips.get("no option volume", 0) + 1
            continue
        r = pin_trade(g, k)
        if r is None:
            skips["already at the strike"] = skips.get("already at the strike", 0) + 1
            continue
        rows.append((d, r[0], 1, r[1], abs(k / seen - 1)))
    return pd.DataFrame(rows, columns=["date", "ret", "trades", "how", "gap"]), skips


# ------------------------------------------------------------ C. weak closes in country funds
def positions(d, below=LOW, above=None):
    """1 on each day whose close is bought or still held into the next session. above None: always out at the next close
    (and in again if that close is weak too); otherwise held until a close with strength above `above`."""
    rng = (d["high"] - d["low"]).values
    s = np.where(rng > 0, (d["close"] - d["low"]).values / np.where(rng > 0, rng, 1), 0.5)
    pos, held = np.zeros(len(s)), False
    for i in range(len(s)):
        held = (s[i] < below) if (not held or above is None) else not s[i] > above
        pos[i] = held
    return pd.Series(pos, index=d.index)


def book(funds, cost, above=None):
    """Daily result of the whole pot with an equal share for each fund. One row per session with money at work (or an
    exit cost to pay). Returns (rows, number of purchases, extra over each fund's own average day)."""
    n, parts, extra, bought = len(funds), [], [], {}
    for s, d in funds.items():
        r = d["close"].pct_change()
        pos = positions(d, above=above)
        into = pos.shift(1).fillna(0)                       # held into today from yesterday's close
        change = pos.diff().abs().fillna(pos)
        # Half the round trip each time the holding changes. A one-day hold renewed at the same close is not sold and rebought.
        parts.append((into * r.fillna(0) - change * cost / 2).rename(s))
        extra.append((into * (r - r.mean()).fillna(0) - change * cost / 2).rename(s))
        bought[s] = [x for x, c, p in zip(d.index, pos.diff().fillna(pos), pos) if c > 0]
    w, e = pd.concat(parts, axis=1).sort_index().fillna(0), pd.concat(extra, axis=1).sort_index().fillna(0)
    active = (w != 0).any(axis=1)
    f = lambda x: pd.DataFrame(dict(date=list(x.index[active]), ret=(x.sum(axis=1) / n)[active].values, trades=1))
    return f(w), bought, f(e)


# ------------------------------------------------------------ diagnostic: 15:55 instead of 16:00
def at_1555(bars):
    """Daily frame: the day as it ended, plus the price, high and low as they stood at 15:55. Every session is kept, because a
    live elf sees them all. Trading halts leave gaps in 5-minute bars, so a day is judged by its last bar and not by a count
    of 78 (the first run did that, lost the halted days of March 2020 and misstated the SPY bounce). `full` is False on
    early-close days, when the elves make no decision but the day still counts as history."""
    rows = {}
    for d, g in bars.groupby(bars.index.date):
        t = g.index.strftime("%H:%M")
        full = t[-1] == "15:55"
        e = g[t <= "15:50"] if full else g
        rows[d] = (g["close"].iloc[-1], g["high"].max(), g["low"].min(), e["close"].iloc[-1], e["high"].max(), e["low"].min(), full)
    return pd.DataFrame.from_dict(rows, orient="index", columns=["close", "high", "low", "px", "hi55", "lo55", "full"])


def live_ibs(d, below=LOW, above=0.5):
    """Bar strength as a live elf would trade it: read and filled at 15:55."""
    rng = (d.hi55 - d.lo55).values
    s = np.where(rng > 0, (d.px - d.lo55).values / np.where(rng > 0, rng, 1), 0.5)
    return _hold(d, s < below, s > above, start=1)


def live_rsi(d, below=15):
    """The RSI(2) bounce as the elves trade it: earlier closes plus the 15:55 price, filled at that price."""
    c, px = d["close"].values, d.px.values
    up = down = 0.0
    sig = np.zeros(len(c), bool)
    for i in range(1, len(c)):
        a, b = max(px[i] - c[i - 1], 0), max(c[i - 1] - px[i], 0)
        u, v = (up + a) / 2, (down + b) / 2
        sig[i] = v > 0 and 100 - 100 / (1 + u / v) < below
        a, b = max(c[i] - c[i - 1], 0), max(c[i - 1] - c[i], 0)
        up, down = (up + a) / 2, (down + b) / 2
    out = np.concatenate([[False], px[1:] > d["high"].values[:-1]])
    return _hold(d, sig, out, start=10)


def _hold(d, enter, leave, start):
    ok = d["full"].values.astype(bool) if "full" in d else np.ones(len(d), bool)
    enter, leave = np.asarray(enter) & ok, np.asarray(leave) & ok
    px, days, rows, i = d.px.values, list(d.index), [], start
    while i < len(px) - 1:
        if enter[i]:
            j = i + 1
            while j < len(px) - 1 and not leave[j]:
                j += 1
            rows.append((days[i], px[j] / px[i] - 1, 1, j - i))
            i = j + 1
        else:
            i += 1
    return pd.DataFrame(rows, columns=["date", "ret", "trades", "held"])


# ------------------------------------------------------------ data
def _ask(fn, what):
    for n in range(6):
        try:
            return fn()
        except Exception as e:
            print(f"{what} retry {type(e).__name__} {str(e)[:80]}", flush=True)
            time.sleep(5 + 10 * n)
    return None


def share_bars(client, sym, first, minutes=None, adjust="ALL"):
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
    tf = TimeFrame(minutes, TimeFrameUnit.Minute) if minutes else TimeFrame.Day
    last = datetime(2025, 12, 29, tzinfo=NY) - timedelta(minutes=1)
    time.sleep(1.0)
    df = _ask(lambda: client.get_stock_bars(StockBarsRequest(symbol_or_symbols=sym, timeframe=tf, start=first, end=last, feed=DataFeed.SIP,
                                                             adjustment=getattr(Adjustment, adjust))).df.droplevel(0), sym)
    if df is None:
        raise SystemExit(f"no bars for {sym}")
    df.index = df.index.tz_convert(NY)
    df = df[["open", "high", "low", "close", "volume"]].astype(float)
    df = df[~df.index.duplicated()]
    if minutes:
        df = df.between_time("09:30", "15:55")
    else:
        df.index = [x.date() for x in df.index]
    assert max(x if isinstance(x, date) and not isinstance(x, datetime) else x.date() for x in df.index) < LOCKBOX_START
    print(f"bars {sym} {len(df)}", flush=True)
    return df


def option_volume(client, sym):
    from alpaca.data.requests import OptionBarsRequest
    from alpaca.data.timeframe import TimeFrame, TimeFrameUnit

    def ask(day, strikes):
        names = {pb.occ_symbol(sym, day, k, c): k for k in strikes for c in (True, False)}
        start = datetime(day.year, day.month, day.day, 9, 30, tzinfo=NY)
        time.sleep(0.32)
        df = _ask(lambda: client.get_option_bars(OptionBarsRequest(symbol_or_symbols=list(names), timeframe=TimeFrame(5, TimeFrameUnit.Minute),
                                                                   start=start, end=start + timedelta(hours=2, minutes=29))).df, f"{sym} {day}")
        if df is None or df.empty:
            return None
        v = df[[x < start + timedelta(hours=2, minutes=30) for x in df.index.get_level_values(1)]]["volume"].groupby(level=0).sum()
        out = {}
        for s, n in v.items():
            out[names[s]] = out.get(names[s], 0) + float(n)
        return out
    return ask


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="results")
    a = p.parse_args()
    from alpaca.data.historical import OptionHistoricalDataClient, StockHistoricalDataClient
    keys = os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"]
    shares, options = StockHistoricalDataClient(*keys), OptionHistoricalDataClient(*keys)
    first = datetime(2016, 1, 4, tzinfo=NY)
    split = lambda days: sorted(days)[int(len(days) * 0.75)]
    out, meta = [], {}

    funds = {s: share_bars(shares, s, first) for s in COUNTRIES}
    days = sorted(set().union(*[set(d.index) for d in funds.values()]))
    dev_end = split(days)
    meta["countries"] = dict(first=str(days[0]), last=str(days[-1]), days=len(days), develop_to=str(dev_end), variants={})
    for name, above in (("C1 country funds, weak close, out next close", None), ("C2 country funds, weak close, out in the upper half", 0.5)):
        rows, bought, extra = book(funds, 0.0004, above)
        r = report(name, rows, 0.0, dev_end)                   # costs are already inside the book
        r["cost_bps"] = 4.0
        out.append(r)
        cut = lambda x, dev: x[(x.date < dev_end) if dev else (x.date >= dev_end)]["ret"]
        dear, free = book(funds, 0.0008, above)[0], book(funds, 0.0, above)[0]
        meta["countries"]["variants"][name] = dict(
            purchases_develop=sum(x < dev_end for v in bought.values() for x in v), purchases_validate=sum(x >= dev_end for v in bought.values() for x in v),
            at_8bp=dict(dev=stats(cut(dear, True)), val=stats(cut(dear, False))), before_costs=dict(dev=stats(cut(free, True)), val=stats(cut(free, False))),
            above_usual=dict(dev=stats(cut(extra, True)), val=stats(cut(extra, False))))

    five = {s: share_bars(shares, s, first, 5) for s in ("SPY", "QQQ", "IWM")}
    full = {s: at_1555(b) for s, b in five.items()}
    half = fetch(("SPY", "QQQ", "IWM"))                        # the data the passes were made on: batch 22's own daily frame
    tested = {s: daily(half[s]) for s in half}
    dev2 = split(list(tested["SPY"].index))
    out.append(report("C3 IWM, weak close, out in the upper half", ibs_bounce(tested["IWM"], LOW), 0.0001, dev2))

    checks = {}
    for name, s, close_rule, live_rule in (("RSI bounce SPY", "SPY", rsi_bounce, live_rsi), ("RSI bounce QQQ", "QQQ", rsi_bounce, live_rsi),
                                           ("Bar strength QQQ", "QQQ", lambda d: ibs_bounce(d, LOW), live_ibs)):
        x, y = close_rule(tested[s]), live_rule(full[s])
        checks[name] = dict(at_close=stats(x.ret - 0.0001), at_1555=stats(y.ret - 0.0001), worst_1555_pct=round(float(y.ret.min() * 100), 2),
                            at_1555_develop=stats((y.ret - 0.0001)[[z < dev2 for z in y.date]]), at_1555_validate=stats((y.ret - 0.0001)[[z >= dev2 for z in y.date]]),
                            same_entry_days=round(len(set(x.date) & set(y.date)) / max(1, len(x)), 2))
    meta["decide_at_1555"] = dict(sessions=len(full["SPY"]), develop_to=str(dev2), rules=checks)

    book_file = Path(a.out) / "batch23.json"
    before = json.loads(book_file.read_text()) if book_file.exists() else dict(meta={}, results=[])
    for name, s in (("K1 same-day pinning SPY", "SPY"), ("K2 same-day pinning QQQ", "QQQ")):
        if name in before["meta"]:                            # a repeat run keeps the pinning result it already has
            out += [r for r in before["results"] if r["strategy"] == name]
            meta[name] = before["meta"][name]
            continue
        raw = share_bars(shares, s, datetime(2024, 2, 5, tzinfo=NY), 5, adjust="SPLIT")      # strikes need unadjusted dividends
        df, skips = pin_days(raw, option_volume(options, s))
        ds = [d for d in sorted(set(raw.index.date))]
        r = report(name, df, 0.0001, split(ds))
        out.append(r)
        meta[name] = dict(days=len(ds), develop_to=str(split(ds)), traded=len(df), skips=skips, reached_strike=round(float((df.how == "strike").mean()), 2) if len(df) else None,
                          median_gap_bps=round(float(df.gap.median() * 1e4), 1) if len(df) else None)

    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "batch23.json").write_text(json.dumps(dict(meta=meta, results=out), indent=1, default=float))
    print(json.dumps(meta, default=float))
    for r in out:
        print(r["strategy"], "| gross", r.get("gross_bps"), "| dev", r["dev"], "| val", r["val"], "|", r["by_year"])


if __name__ == "__main__":
    main()
