"""Thirteenth research batch: Treasury auctions, month-end bond buying, the oil report and a cross from a reel.
Declared in research/log.md on 1 January 2027 before running. Develop and validate only: each price file is cut at
the lock-box as it is read, before any rule sees it.

    python batch13.py --dates                     # auction days from the US Treasury, into data/auctions.json
    python batch13.py --minutes                   # 1-minute bars for QQQ and SPY
    python batch13.py --data data --out results
    python batch13.py --dates --lockbox && python batch13.py --lockbox      # the single opening, auction rule only

Common rules: full sessions only and never a scheduled early close, a signal is read at a bar's close and filled at
the next bar's open, out by 15:50. Each function returns one row per day traded: date, ret (before costs), trades.
Bar k opens at 09:30 plus 5k minutes, so bar 1 is 09:35, 12 is 10:30, 41 is 12:55, 43 is 13:05 and 76 is 15:50.
"""
import argparse
import json
import os
import re
import urllib.parse
import urllib.request
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar

from batch7 import FLAT, _days, _frame, after_costs
from batch11 import month_sessions
from engine import TZ, load_bars
from research import LOCKBOX_START, stats

# Few trades a year, so the first three use 2016 onwards. The cross uses the same split as every other share test.
LONG = (date(2016, 1, 1), date(2023, 1, 1))
SHORT = (date(2021, 12, 27), date(2024, 12, 26))
TREASURY = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query"


# ------------------------------------------------------------------ calendar

def early_close(d):
    """Scheduled 13:00 closes: 3 July, the day after Thanksgiving, Christmas Eve."""
    if (d.month, d.day) in ((7, 3), (12, 24)) and d.weekday() < 4:
        return True
    return d.month == 11 and d.weekday() == 4 and 23 <= d.day <= 29


def sessions(bars):
    return [(d, g) for d, g in _days(bars) if not early_close(d)]


def report_days(start, end):
    """Wednesdays with an oil report at 10:30: every Wednesday in a week with no federal holiday from Monday to
    Wednesday. Holiday weeks move the report, so they are left out. The dates are fixed well in advance."""
    off = {x.date() for x in USFederalHolidayCalendar().holidays(str(start), str(end))}
    return {d.date() for d in pd.date_range(start, end, freq="W-WED")
            if not off & {d.date() - timedelta(days=k) for k in range(3)}}


def years_offered(term):
    """10, 20 or 30 for an issue OFFERED at that length, reopenings included ("9-Year 11-Month"), else None."""
    m = re.fullmatch(r"(\d+)-Year(?:\s+(\d+)-Month)?", (term or "").strip(), re.I)
    months = int(m[1]) * 12 + int(m[2] or 0) if m else 0
    return next((y for y in (10, 20, 30) if 12 * y - 6 <= months <= 12 * y), None)


def parse_auctions(rows):
    """Days with a 10, 20 or 30-year auction that closed at 13:00. No inflation-linked or floating-rate issues.
    Corrected on 1 January 2027: uses the term as offered, not the "original" term, which the Treasury can change after
    the result (5 November 2019). Leaves out the Treasury's small test auctions, under USD 1bn, which hedge nothing."""
    out = set()
    for r in rows:
        if (years_offered(r["security_term"]) and r["inflation_index_security"] == "No" and r["floating_rate"] == "No"
                and float(r["offering_amt"]) >= 1e9
                and r["closing_time_comp"].strip().upper() in ("01:00 PM", "1:00 PM", "13:00")):
            out.add(date.fromisoformat(r["auction_date"]))
    return out


def fetch_auctions(folder, until=LOCKBOX_START):
    q = {"fields": "auction_date,security_type,security_term,original_security_term,inflation_index_security,"
                   "floating_rate,closing_time_comp,offering_amt",
         "filter": f"auction_date:gte:2016-01-01,auction_date:lt:{until},security_type:in:(Note,Bond)",
         "page[size]": "5000"}
    with urllib.request.urlopen(f"{TREASURY}?{urllib.parse.urlencode(q)}", timeout=60) as r:
        got = json.load(r)
    days = sorted(parse_auctions(got["data"]))
    print(f"{len(got['data'])} note and bond auctions, {len(days)} days kept; sample {got['data'][:2]}")
    by_year = pd.Series([d.year for d in days]).value_counts().sort_index().to_dict()
    print(by_year)
    for r in got["data"]:
        if r["auction_date"] in ("2019-11-05", "2021-12-02") or (date.fromisoformat(r["auction_date"]) in days) != (
                r["original_security_term"] in ("10-Year", "20-Year", "30-Year") and r["inflation_index_security"] == "No"):
            print("check:", r)
    assert not {date(2019, 11, 5), date(2021, 12, 2)} & set(days), "a day the review threw out is still in the list"
    # 24 a year before the 20-year bond returned in May 2020, about 36 after. Two can share a day.
    assert got["meta"]["total-count"] == len(got["data"]), "the list came back in more than one page"
    assert set(by_year) == set(range(2016, 2026 if until == LOCKBOX_START else until.year + (until > date(until.year, 1, 15)))) and all(18 <= n <= 36 for n in by_year.values()), by_year
    Path(folder).mkdir(exist_ok=True)
    (Path(folder) / "auctions.json").write_text(json.dumps([str(d) for d in days]))


# ------------------------------------------------------------------ rules

def auction_day(bars, days, leg="both"):
    """Short 09:35 to 12:55, then long 13:05 to 15:50, on the days given."""
    rows = []
    for d, g in bars.groupby(bars.index.date):
        if d not in days or early_close(d):
            continue
        # A halted day still counts: a live trade could not have avoided it. The fill is the next bar that traded.
        at = [g["open"][g.index >= pd.Timestamp(f"{d} {t}", tz=TZ)] for t in ("09:35", "12:55", "13:05", "15:50")]
        if any(x.empty for x in at):
            print(f"auction day {d} has no price for one of its four fills")
            continue
        a, b, c, e = (x.iloc[0] for x in at)
        before, after = 1 - b / a, e / c - 1
        rows.append((d, dict(both=before + after, before=before, after=after)[leg], 2 if leg == "both" else 1))
    return _frame(rows)


def month_end(bars, others=False):
    """Long 09:35 to 15:50 on the last three sessions of the month. others=True: every other day, as a control."""
    rows = []
    for d, g in sessions(bars):
        if (d in month_sessions(d.year, d.month)[-3:]) != others:
            o = g["open"].values
            rows.append((d, o[FLAT] / o[1] - 1, 1))
    return _frame(rows)


def oil_report(bars, days, push=0.003):
    """If the 10:30 bar moves 0.3% or more, take the other side from 10:35 to 11:00."""
    rows = []
    for d, g in sessions(bars):
        if d in days:
            o = g["open"].values
            move = g["close"].values[12] / o[12] - 1
            if abs(move) >= push:
                rows.append((d, (-1 if move > 0 else 1) * (o[18] / o[13] - 1), 1))
    return _frame(rows)


def minute_days(bars):
    """[(date, 390 one-minute rows)]. A missing minute is a flat bar at the last price with no volume."""
    out = []
    for d, g in bars.groupby(bars.index.date):
        if early_close(d) or len(g) < 385 or g.index[0].strftime("%H:%M") != "09:30":
            continue
        g = g.reindex(pd.date_range(g.index[0], periods=390, freq="1min"))
        last = g["close"].ffill()
        g = g.assign(volume=g["volume"].fillna(0), close=last)
        for c in ("open", "high", "low"):
            g[c] = g[c].fillna(last)
        out.append((d, g))
    return out


def ema_vwap_cross(bars, span=9):
    """3-minute bars. Long when the 9 EMA crosses above session VWAP at a close, short when it crosses below, from
    09:45 to 15:30. The opposite cross closes and turns the trade round; the rest leave at 15:50. The average
    carries over from the session before, as on a chart of regular hours."""
    days = minute_days(bars)
    if not days:
        return _frame([])
    closes = np.concatenate([g["close"].values[2::3] for _, g in days])
    ema = pd.Series(closes).ewm(span=span, adjust=False).mean().values.reshape(len(days), 130)
    rows = []
    for i, (d, g) in enumerate(days):
        o, v = g["open"].values, g["volume"].values
        typical = (g["high"].values + g["low"].values + g["close"].values) / 3
        vwap = (np.cumsum(typical * v) / np.maximum(np.cumsum(v), 1))[2::3]
        above = ema[i] > vwap
        pos, entry, ret, n = 0, 0.0, 0.0, 0
        for k in range(4, 130):                 # bar 4 closes at 09:45
            m = 3 * (k + 1)                     # the minute the next bar opens
            if m >= 380:
                break
            if above[k] == above[k - 1]:
                continue
            side = 1 if above[k] else -1
            if pos:                             # already in, so this is the opposite cross
                ret += pos * (o[m] / entry - 1)
                pos = 0
            if m <= 360:                        # no new trades after 15:30
                pos, entry, n = side, o[m], n + 1
        if pos:
            ret += pos * (o[380] / entry - 1)   # 15:50
        if n:
            rows.append((d, ret, n))
    return _frame(rows)


# ------------------------------------------------------------------ data and report

def fetch_minutes(folder, symbols=("QQQ", "SPY")):
    from datetime import datetime, timezone
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame
    client = StockHistoricalDataClient(os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"])
    Path(folder).mkdir(exist_ok=True)
    months = pd.date_range("2021-12-01", LOCKBOX_START, freq="MS")
    for s in symbols:
        parts = []
        for a in months:
            b = min(a + pd.offsets.MonthBegin(1), pd.Timestamp(LOCKBOX_START))
            df = client.get_stock_bars(StockBarsRequest(
                symbol_or_symbols=s, timeframe=TimeFrame.Minute, start=datetime(a.year, a.month, a.day, tzinfo=timezone.utc),
                end=datetime(b.year, b.month, b.day, tzinfo=timezone.utc), feed=DataFeed.SIP, adjustment=Adjustment.SPLIT)).df
            df = df.droplevel(0).reset_index()
            t = df["timestamp"].dt.tz_convert(TZ)
            keep = (t.dt.hour * 60 + t.dt.minute).between(570, 959)
            parts.append(df.loc[keep, ["timestamp", "open", "high", "low", "close", "volume"]])
        x = pd.concat(parts)
        x.to_csv(Path(folder) / f"{s}_1min.csv", index=False)
        print(f"{s}: {len(x)} one-minute bars, {x.timestamp.iloc[0]} to {x.timestamp.iloc[-1]}", flush=True)


def load_minutes(path):
    df = pd.read_csv(path)
    df.index = pd.to_datetime(df.pop("timestamp"), utc=True).dt.tz_convert(TZ)
    df = df.sort_index().astype(float)
    return df[~df.index.duplicated()]


def open_lockbox(folder, out):
    """The single opening for the auction rule (rules 4 and 12). Runs once; the result stands."""
    name, path = "Treasury auction days TLT", Path(out) / "lockbox.json"
    done = json.loads(path.read_text()) if path.exists() else {}
    if name in done:
        raise SystemExit(f"The lock-box has already been opened for '{name}'. The result stands.")
    days = {date.fromisoformat(x) for x in json.loads((Path(folder) / "auctions.json").read_text())}
    earlier = {date.fromisoformat(x) for x in json.loads((Path(out) / "auction_days.json").read_text())}
    assert {d for d in days if d < LOCKBOX_START} == earlier, "the auction list has changed since the test"
    tested = json.loads((Path(out) / "batch13.json").read_text())["rules"]["1. Treasury auction days, TLT"]
    raw = auction_day(load_bars(Path(folder) / "TLT.csv"), days)
    at = {c: after_costs(raw, c / 1e4) for c in (1, 1.5, 2)}
    r = at[1]
    before, box = r[r.date < LOCKBOX_START], r[r.date >= LOCKBOX_START]
    assert len(before) == tested["develop"]["n"] + tested["validate"]["n"], "the earlier days do not reproduce"
    st, all_ = stats(box["ret"].astype(float)), stats(r["ret"].astype(float))
    missed = sorted(str(d) for d in days if d >= LOCKBOX_START and d not in set(box.date))
    st.update(first_day=str(box.date.min()), last_day=str(box.date.max()), combined_t=all_["t"], combined_days=all_["n"],
              days_missed=missed, before_t=stats(before["ret"].astype(float))["t"],
              at_other_costs={f"{c} bp a trade": dict(year=stats(x[x.date >= LOCKBOX_START]["ret"].astype(float))["mean_bps"],
                                                      combined_t=stats(x["ret"].astype(float))["t"]) for c, x in at.items()},
              without_best_five_t=stats(r["ret"].astype(float).sort_values().iloc[:-5])["t"],
              passed=bool(st["mean_bps"] > 0 and all_["t"] > 3))
    done[name] = st
    path.write_text(json.dumps(done, indent=1))
    print(json.dumps(st))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data")
    p.add_argument("--out", default="results")
    p.add_argument("--dates", action="store_true")
    p.add_argument("--minutes", action="store_true")
    p.add_argument("--lockbox", action="store_true")
    a = p.parse_args()
    if a.dates:
        return fetch_auctions(a.data, date.today()) if a.lockbox else fetch_auctions(a.data)
    if a.lockbox:
        return open_lockbox(a.data, a.out)
    if a.minutes:
        return fetch_minutes(a.data)
    cut = lambda b: b[b.index.date < LOCKBOX_START]
    tlt, uso = (cut(load_bars(Path(a.data) / f"{s}.csv")) for s in ("TLT", "USO"))
    qqq, spy = (cut(load_minutes(Path(a.data) / f"{s}_1min.csv")) for s in ("QQQ", "SPY"))
    auctions = {date.fromisoformat(x) for x in json.loads((Path(a.data) / "auctions.json").read_text())}
    reports = report_days(date(2016, 1, 1), LOCKBOX_START)
    weekdays = {d for d in set(tlt.index.date) if d not in auctions}
    # Other Mondays, Tuesdays, Thursdays and Fridays, for the oil rule's control.
    no_report = {d for d in set(uso.index.date) if d.weekday() != 2}
    tests = [  # name, daily results, round-trip cost, split, counts as an attempt
        ("1. Treasury auction days, TLT", auction_day(tlt, auctions), 0.0001, LONG, True),
        ("   control: every other day", auction_day(tlt, weekdays), 0.0001, LONG, False),
        ("   1 at 1.5 bp a trade", auction_day(tlt, auctions), 0.00015, LONG, False),
        ("   1 at 2 bp a trade", auction_day(tlt, auctions), 0.0002, LONG, False),
        ("   part: short before the auction", auction_day(tlt, auctions, "before"), 0.0001, LONG, False),
        ("   part: long after the auction", auction_day(tlt, auctions, "after"), 0.0001, LONG, False),
        ("2. Month-end duration buying, TLT", month_end(tlt), 0.0001, LONG, True),
        ("   control: every other day", month_end(tlt, others=True), 0.0001, LONG, False),
        ("3. Oil inventory report fade, USO", oil_report(uso, reports), 0.0002, LONG, True),
        ("   control: same rule, days with no report", oil_report(uso, no_report), 0.0002, LONG, False),
        ("4. EMA and VWAP cross, QQQ", ema_vwap_cross(qqq), 0.0001, SHORT, True),
        ("4. EMA and VWAP cross, SPY", ema_vwap_cross(spy), 0.0001, SHORT, True),
    ]
    out = dict(meta=dict(lockbox_from=str(LOCKBOX_START), auctions=len(auctions), report_days=len(reports),
                         data={n: [str(b.index[0].date()), str(b.index[-1].date()), len(set(b.index.date))]
                               for n, b in (("TLT", tlt), ("USO", uso), ("QQQ", qqq), ("SPY", spy))}), rules={})
    L = ["# Thirteenth batch\n", "Average basis points per day traded, after costs. The lock-box is not read.\n",
         json.dumps(out["meta"]) + "\n", "| Rule | Develop | Validate | Before costs, all | Clears |", "|---|---|---|---|---|"]
    years = []
    f = lambda x: f"{x['mean_bps']:+.1f} (t {x['t']:.2f}, {x['n']} days, {x['trades']} trades)" if x["n"] else "none"
    for name, raw, cost, (start, val), counts in tests:
        net = after_costs(raw, cost)
        net["ret"] = net["ret"].astype(float)
        net = net[net.date >= start]
        st = {}
        for k, part in dict(develop=net[net.date < val], validate=net[net.date >= val]).items():
            st[k] = dict(stats(part["ret"]), trades=int(part["trades"].sum()))
        gross = round(float(raw["ret"].astype(float)[raw.date >= start].mean()) * 1e4, 2)
        clears = bool(counts and st["develop"]["t"] > 2.5 and st["develop"]["n"] >= 100 and st["validate"]["mean_bps"] > 0)
        by_year = {int(y): round(float(g["ret"].mean()) * 1e4, 1) for y, g in net.groupby([d.year for d in net.date])}
        out["rules"][name.strip() + ("" if counts else f" [{len(out['rules'])}]")] = dict(st, gross_bps=gross, clears=clears, attempt=counts, by_year=by_year)
        L.append(f"| {name.strip()} | {f(st['develop'])} | {f(st['validate'])} | {gross:+.1f} | {('yes' if clears else 'no') if counts else 'not an attempt'} |")
        years.append(f"- {name.strip()}: " + ", ".join(f"{y}: {v:+}" for y, v in by_year.items()))
    L += ["\n## By year\n"] + years
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "batch13.json").write_text(json.dumps(out, indent=1, default=float))
    (Path(a.out) / "batch13.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
