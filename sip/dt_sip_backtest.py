#!/usr/bin/env python3
"""Stocks-in-play opening-range breakout back-test (long only), adapted from Zarattini, Barbon
and Aziz (2024), "A Profitable Day Trading Strategy For The U.S. Equity Market".

Each day, for every stock in the universe:
  Filters (from prior days only, no look-ahead): open > $5; 14-day average daily volume >= 1m
  shares; 14-day ATR > $0.50.
  Relative volume (RV) = volume of the first 5-minute bar / average first-bar volume over the
  previous 14 days. Keep RV >= --min-rv (default 1).
  Long only: the opening range (first --or-bars bars) must close above its open.
  Rank by RV and keep the top N (N = 1, 3, 5, 10, 20 tested).
Trade: buy stop at the opening-range high, filled at max(bar open, range high) on the first later
bar whose high exceeds it. Stop = entry - stop_atr x ATR14 (0.05 / 0.10 / 0.20 tested). If the
entry bar's low reaches the stop, the stop is assumed hit (conservative; --entry-bar optimistic
counts it only if the bar closes below the stop, since 5-minute bars cannot show the order). Otherwise exit at the
last bar's close (the US close). No target.
R after costs = (exit - entry - cost x entry) / (entry - stop). Also reports % per trade.

Input: a folder of daily gz CSVs (isa-price-feed intraday/us) or one CSV, columns
datetime,ticker,open,high,low,close,volume. The session is taken from each day's own bars
(regular hours), so the UK/US clock-change weeks need no adjustment.

  python dt_sip_backtest.py --bars isa-price-feed/intraday/us --cost 0.0006
"""
import argparse
import glob
import os
import numpy as np
import pandas as pd


def load(path):
    files = sorted(glob.glob(os.path.join(path, "*.csv*"))) if os.path.isdir(path) else [path]
    b = pd.concat([pd.read_csv(f, parse_dates=["datetime"]) for f in files], ignore_index=True)
    b.columns = [c.strip().lower() for c in b.columns]
    b = b.dropna(subset=["open", "high", "low", "close"]).sort_values(["ticker", "datetime"])
    b["day"] = b["datetime"].dt.normalize()
    return b


def daily_table(b, or_bars):
    g = b.groupby(["ticker", "day"], sort=True)
    d = g.agg(open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"),
              volume=("volume", "sum"), bars=("close", "size"))
    b["k"] = g.cumcount()
    orb = b[b["k"] < or_bars].groupby(["ticker", "day"]).agg(
        or_open=("open", "first"), or_high=("high", "max"), or_close=("close", "last"), or_vol=("volume", "sum"))
    first = b[b["k"] == 0].groupby(["ticker", "day"])["volume"].first().rename("v1")
    d = d.join(orb).join(first).reset_index().sort_values(["ticker", "day"])
    pc = d.groupby("ticker")["close"].shift(1)
    tr = np.maximum(d["high"] - d["low"], np.maximum((d["high"] - pc).abs(), (d["low"] - pc).abs()))
    d["tr"] = tr
    grp = d.groupby("ticker")
    # prior-day statistics only (shift(1) before rolling): no look-ahead
    d["atr14"] = grp["tr"].transform(lambda s: s.shift(1).rolling(14, min_periods=14).mean())
    d["adv14"] = grp["volume"].transform(lambda s: s.shift(1).rolling(14, min_periods=14).mean())
    d["v1_14"] = grp["or_vol"].transform(lambda s: s.shift(1).rolling(14, min_periods=14).mean())
    d["rv"] = d["or_vol"] / d["v1_14"]
    return d


def simulate(b, cands, or_bars, stop_atr, cost, optimistic=False):
    """cands: rows of the daily table chosen for trading. Returns DataFrame of trades."""
    idx = b.set_index(["ticker", "day"]).sort_index()
    out = []
    for r in cands.itertuples():
        bars = idx.loc[(r.ticker, r.day)]
        later = bars.iloc[or_bars:]
        if not (later["high"].values > r.or_high).any():
            continue
        i = int(np.argmax(later["high"].values > r.or_high))
        eb = later.iloc[i]
        entry = max(eb["open"], r.or_high)
        stop = entry - stop_atr * r.atr14
        if stop <= 0 or entry - stop <= 0:
            continue
        gapped = eb["open"] >= r.or_high  # filled at the open, so any low in the bar came after entry
        stopped_in_bar = eb["low"] <= stop if (not optimistic or gapped) else eb["close"] <= stop
        if stopped_in_bar:
            exit_ = stop
        else:
            after = later.iloc[i + 1:]
            hits = after[after["low"] <= stop]
            exit_ = stop if not hits.empty else (after["close"].iloc[-1] if not after.empty else eb["close"])
            if not hits.empty:
                exit_ = min(stop, hits["open"].iloc[0])  # gap through the stop fills at the open
        risk = entry - stop
        out.append((r.day, r.ticker, r.rv, entry, stop, exit_, (exit_ - entry - cost * entry) / risk,
                    exit_ / entry - 1 - cost))
    return pd.DataFrame(out, columns=["day", "ticker", "rv", "entry", "stop", "exit", "r", "pct"])


def main(a):
    b = load(a.bars)
    d = daily_table(b, a.or_bars)
    ok = (d["open"] > 5) & (d["adv14"] >= 1e6) & (d["atr14"] > 0.5) & (d["rv"] >= a.min_rv) \
        & (d["or_close"] > d["or_open"]) & d["atr14"].notna()
    elig = d[ok].copy()
    elig["rank"] = elig.groupby("day")["rv"].rank(ascending=False, method="first")
    days = sorted(d.loc[d["atr14"].notna(), "day"].unique())
    if not days:
        raise SystemExit("Need at least 15 sessions of bars for the 14-day filters.")
    mid = days[len(days) // 2]
    print(f"STOCKS-IN-PLAY ORB (long only)  {b['ticker'].nunique()} tickers, {len(days)} tradeable sessions "
          f"{pd.Timestamp(days[0]).date()} to {pd.Timestamp(days[-1]).date()}, opening range {5 * a.or_bars} min, "
          f"cost {a.cost:.2%} round trip, entry bar {a.entry_bar}\n")
    rows = []
    for stop_atr in a.stops:
        trades_all = simulate(b, elig[elig["rank"] <= max(a.tops)], a.or_bars, stop_atr, a.cost, a.entry_bar == "optimistic")
        if trades_all.empty:
            continue
        trades_all = trades_all.merge(elig[["ticker", "day", "rank"]], on=["ticker", "day"])
        for n in a.tops:
            t = trades_all[trades_all["rank"] <= n]
            if t.empty:
                continue
            e, l = t[t["day"] < mid]["r"], t[t["day"] >= mid]["r"]
            daily = t.groupby("day")["r"].mean()
            rows.append((n, stop_atr, len(t), (t["r"] > 0).mean(), t["r"].mean(), t["pct"].mean(),
                         e.mean() if len(e) else np.nan, l.mean() if len(l) else np.nan, (daily > 0).mean()))
            if a.trades and n == a.tops[0] and stop_atr == a.stops[0]:
                t.to_csv(a.trades, index=False)
    out = pd.DataFrame(rows, columns=["top_n", "stop_atr", "trades", "win", "exp_R", "avg_pct", "early_R",
                                      "late_R", "pos_days"])
    show = out.copy()
    for c in ["win", "pos_days"]:
        show[c] = show[c].map(lambda v: f"{v:.0%}")
    for c in ["exp_R", "early_R", "late_R"]:
        show[c] = show[c].map(lambda v: "" if pd.isna(v) else f"{v:+.2f}")
    show["avg_pct"] = show["avg_pct"].map(lambda v: f"{v:+.2%}")
    print(show.to_string(index=False))
    good = out[(out["early_R"] > 0) & (out["late_R"] > 0)]
    print(f"\nSettings positive in both halves: {len(good)} of {len(out)}")
    if len(days) < 120:
        print(f"Only {len(days)} sessions: an illustration, not evidence (gate needs 120).")
    if a.out:
        out.to_csv(a.out, index=False)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--bars", required=True, help="Folder of daily CSV(.gz) files or one CSV")
    p.add_argument("--cost", type=float, default=0.0006)
    p.add_argument("--or-bars", type=int, default=1, help="Opening range in 5-minute bars (1 = 5 minutes)")
    p.add_argument("--min-rv", type=float, default=1.0)
    p.add_argument("--tops", type=int, nargs="+", default=[1, 3, 5, 10, 20])
    p.add_argument("--stops", type=float, nargs="+", default=[0.05, 0.10, 0.20])
    p.add_argument("--entry-bar", choices=["conservative", "optimistic"], default="conservative",
                   help="Entry bar touching the stop: conservative = stopped; optimistic = stopped only if it closes "
                        "below the stop. 5-minute bars cannot tell which came first; the truth lies between")
    p.add_argument("--trades", help="Write the trades of the first top_n / stop setting to CSV")
    p.add_argument("--out")
    main(p.parse_args())
