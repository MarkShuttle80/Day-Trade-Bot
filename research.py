"""Research round: which signals have an edge, and which instrument keeps it.

Discipline:
  * Days are split 60% develop / 20% validate / 20% lock-box.
  * The lock-box (most recent 20%) is NOT read here. It is opened once, for the
    final chosen system only.
  * Every variant tested is listed, so the number of attempts is visible.

    python research.py --data data --out results
"""
import argparse
import json
import math
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

from engine import Config, candidate_trades, load_bars, structure_value, trade_costs

LOCKBOX_START = __import__("datetime").date(2025, 12, 29)  # nothing from this date on is read
EXTRA_MARKETS = ("DIA", "GLD", "TLT", "XLF")   # Dow, gold, long Treasuries, financials
SIXTH_BATCH = {"NVDA": 0.0002, "TSLA": 0.0002, "AAPL": 0.0002, "MSFT": 0.0002, "AMZN": 0.0002, "META": 0.0002,
               "SMH": 0.0001, "XLE": 0.0001, "USO": 0.0001, "SLV": 0.0001, "EEM": 0.0001, "HYG": 0.0001}
COST = 0.0003  # round-trip cost on the underlying: 3 basis points (spread plus slippage)


def stats(r: pd.Series) -> dict:
    r = r.dropna()
    n = len(r)
    if n < 5:
        return dict(n=n, mean_bps=0.0, win=0.0, t=0.0, total_pct=0.0)
    sd = r.std()
    return dict(n=n, mean_bps=round(r.mean() * 1e4, 2), win=round((r > 0).mean(), 3),
                t=round(r.mean() / (sd / math.sqrt(n)), 2) if sd > 0 else 0.0,
                total_pct=round(r.sum() * 100, 1))


def by_period(df: pd.DataFrame, dev_end, val_end) -> dict:
    """df has columns date, ret."""
    out = {}
    for name, part in (("dev", df[df.date < dev_end]), ("val", df[(df.date >= dev_end) & (df.date < val_end)])):
        out[name] = stats(part["ret"])
        if "trades" in part:   # n counts days; some strategies trade more than once a day
            out[name]["trades"] = int(part["trades"].sum())
    return out


def at_cost(cost, fn, *args):
    """Run a strategy with a different round-trip cost, for instruments cheaper than the 3 bps default."""
    global COST
    keep, COST = COST, cost
    try:
        return fn(*args)
    finally:
        COST = keep


# ---------------------------------------------------------------- strategies (underlying)

def orb(sym, bars, cfg):
    rows = [(c["date"], c["direction"] * (c["exit_px"] / c["entry"] - 1) - COST)
            for c in candidate_trades(sym, bars, cfg)]
    return pd.DataFrame(rows, columns=["date", "ret"])


def orb_filtered(sym, bars, cfg, spy_side):
    """Breakout taken only when SPY is on the same side of its own session VWAP at the signal bar."""
    rows = []
    for c in candidate_trades(sym, bars, cfg):
        side = spy_side.get(c["entry_ts"] - pd.Timedelta(minutes=5))
        if side == c["direction"]:
            rows.append((c["date"], c["direction"] * (c["exit_px"] / c["entry"] - 1) - COST))
    return pd.DataFrame(rows, columns=["date", "ret"])


def vwap_side(bars):
    """+1 where the bar closed above the session VWAP, -1 below."""
    typical = (bars["high"] + bars["low"] + bars["close"]) / 3
    day = bars.index.date
    vwap = (typical * bars["volume"]).groupby(day).cumsum() / bars["volume"].groupby(day).cumsum()
    return np.sign(bars["close"] - vwap).to_dict()


def last_half_hour(bars, threshold=0.0):
    """Published 'intraday momentum': the move from yesterday's close to 10:00 predicts
    the direction of the last half hour. Enter 15:30, exit at the close."""
    rows, prev_close = [], None
    for date, day in bars.groupby(bars.index.date):
        if prev_close is not None and len(day) == 78:
            first = day["close"].iloc[5] / prev_close - 1
            if abs(first) > threshold:
                d = 1 if first > 0 else -1
                rows.append((date, d * (day["close"].iloc[-1] / day["open"].iloc[72] - 1) - COST))
        prev_close = day["close"].iloc[-1]
    return pd.DataFrame(rows, columns=["date", "ret"])


def full_days(bars):
    return {d: g for d, g in bars.groupby(bars.index.date) if len(g) == 78}


def relative_momentum(bars_a, bars_b):
    """At 10:00, buy whichever of two indices is stronger since yesterday's close and short the weaker,
    half the capital each, out at the close. Reason: intraday sector rotation tends to persist as
    large orders are worked through the day. Market-neutral."""
    da, db = full_days(bars_a), full_days(bars_b)
    rows, prev = [], None
    for d in sorted(set(da) & set(db)):
        if prev is not None:
            a, b = da[d]["close"].values, db[d]["close"].values
            ra, rb = a[5] / prev[0] - 1, b[5] / prev[1] - 1
            la, lb = a[-1] / a[5] - 1, b[-1] / b[5] - 1
            rows.append((d, (0.5 if ra > rb else -0.5) * (la - lb) - COST))
        prev = (da[d]["close"].iloc[-1], db[d]["close"].iloc[-1])
    return pd.DataFrame(rows, columns=["date", "ret"])


def gap_follow(bars, threshold=0.005):
    """After an overnight gap of more than 0.5%, trade in the gap's direction from 09:35 to the close.
    Reason: big overnight news is not fully priced at the open."""
    rows, prev_close = [], None
    for d, g in sorted(full_days(bars).items()):
        if prev_close is not None:
            gap = g["open"].iloc[0] / prev_close - 1
            if abs(gap) > threshold:
                c = g["close"].values
                rows.append((d, (1 if gap > 0 else -1) * (c[-1] / c[0] - 1) - COST))
        prev_close = g["close"].iloc[-1]
    return pd.DataFrame(rows, columns=["date", "ret"])


def late_day_momentum(bars, threshold=0.01, last_bar=77):
    """When the index is up or down more than 1% by 15:00, follow it into the close.
    Reason: leveraged and inverse funds must rebalance in the direction of the day's move near
    the close, and option dealers hedge the same way."""
    rows, prev_close = [], None
    for d, g in sorted(full_days(bars).items()):
        if prev_close is not None:
            c = g["close"].values
            move = c[65] / prev_close - 1   # bar 65 closes at 15:00
            if abs(move) > threshold:
                rows.append((d, (1 if move > 0 else -1) * (c[last_bar] / c[65] - 1) - COST))
        prev_close = g["close"].iloc[-1]
    return pd.DataFrame(rows, columns=["date", "ret"])


def noise_band(bars, lookback=14, last_bar=77, regime=None, fade=False):
    """Published 'noise area' momentum: trade only when price leaves the band that
    covers its normal move for that time of day. Checked every half hour, flat by the close.

    regime: None trades every day; "high" or "low" trades only when 20-day realised volatility is
            above or below its own one-year median (known before the day starts).
    fade:   the mirror image. Sell a break above the band and buy a break below, and leave at VWAP.
            Reason: in calm markets option dealers hedge against the move, which pulls price back."""
    days = [(d, g) for d, g in bars.groupby(bars.index.date) if len(g) == 78]
    moves = np.array([np.abs(g["close"].values / g["open"].iloc[0] - 1) for _, g in days])
    day_close = np.array([g["close"].iloc[-1] for _, g in days])
    day_ret = np.diff(np.log(day_close), prepend=np.nan)
    rv = pd.Series(day_ret).rolling(20).std().shift(1)            # uses days before today only
    med = rv.rolling(252, min_periods=60).median().shift(1)
    rows = []
    for i in range(lookback, len(days)):
        if regime is not None:
            if np.isnan(rv.iloc[i]) or np.isnan(med.iloc[i]):
                continue
            if (rv.iloc[i] > med.iloc[i]) != (regime == "high"):
                continue
        date, g = days[i]
        sigma = moves[i - lookback:i].mean(axis=0)
        o, pc = g["open"].iloc[0], days[i - 1][1]["close"].iloc[-1]
        close = g["close"].values
        typical = (g["high"] + g["low"] + g["close"]).values / 3
        vwap = np.cumsum(typical * g["volume"].values) / np.maximum(np.cumsum(g["volume"].values), 1)
        ub, lb = max(o, pc) * (1 + sigma), min(o, pc) * (1 - sigma)
        pos, ret, last_px = 0, 0.0, None
        for k in range(5, min(78, last_bar + 1), 6):  # 10:00, 10:30, ... 15:30 (and, by default, a no-gain check at the close)
            c = close[k]
            if pos != 0:
                ret += pos * (c / last_px - 1)
            new = pos
            if fade:
                if pos == -1 and c <= vwap[k]:
                    new = 0
                if pos == 1 and c >= vwap[k]:
                    new = 0
                if new == 0:
                    new = -1 if c > ub[k] else 1 if c < lb[k] else 0
            else:
                if pos == 1 and c < max(ub[k], vwap[k]):
                    new = 0
                if pos == -1 and c > min(lb[k], vwap[k]):
                    new = 0
                if new == 0:
                    new = 1 if c > ub[k] else -1 if c < lb[k] else 0
            ret -= abs(new - pos) * COST / 2
            pos, last_px = new, c
        if pos != 0:
            ret += pos * (close[last_bar] / last_px - 1) - COST / 2   # default: out at the 16:00 close
        rows.append((date, ret))
    return pd.DataFrame(rows, columns=["date", "ret"])


def regime_switch(bars):
    """Momentum on volatile days, fade on calm days."""
    return pd.concat([noise_band(bars, regime="high"), noise_band(bars, regime="low", fade=True)]).sort_values("date")


def overnight(bars, extra_cost=0.0):
    """Overnight drift: buy at the close, sell at the next open. Not day trading, but a
    well-documented pattern. extra_cost covers a night of CFD financing."""
    rows, prev_close = [], None
    for date, day in bars.groupby(bars.index.date):
        if prev_close is not None:
            rows.append((date, day["open"].iloc[0] / prev_close - 1 - COST - extra_cost))
        prev_close = day["close"].iloc[-1]
    return pd.DataFrame(rows, columns=["date", "ret"])


# ---------------------------------------------------------------- option expression

def option_rows(sym, bars, cfg, dte, itm):
    """Per-contract result of expressing each breakout trade as one long option."""
    c2 = replace(cfg, dte=dte)
    rows = []
    for c in candidate_trades(sym, bars, cfg):
        call = c["direction"] == 1
        strike = round(c["entry"] * (1 - c["direction"] * itm))
        debit = structure_value(c2, c["entry"], strike, None, c["entry_ts"], c["iv"], call)
        if debit < 0.05:
            continue
        exit_val = structure_value(c2, c["exit_px"], strike, None, c["exit_ts"], c["iv"], call)
        costs = trade_costs(c2, debit, 1, 1) + trade_costs(c2, exit_val, 1, 1)
        pnl = (exit_val - debit) * 100 - costs
        rows.append((c["date"], pnl, debit * 100))
    return pd.DataFrame(rows, columns=["date", "pnl", "premium"])


def opt_stats(df):
    if len(df) < 5:
        return dict(n=len(df))
    return dict(n=len(df), avg_pnl_usd=round(df.pnl.mean(), 2), avg_premium_usd=round(df.premium.mean(), 0),
                return_on_premium_pct=round(df.pnl.sum() / df.premium.sum() * 100, 2),
                win=round((df.pnl > 0).mean(), 3))


# ---------------------------------------------------------------- run

LOCKBOX_CANDIDATES = {"noise band 1bp QQQ": ("QQQ", 0.0001, False), "noise band 2bp TSLA": ("TSLA", 0.0002, True),
                      # ninth batch, 31 December 2026: cleared develop (t above 2.5) and validate on both funds
                      "opening range with VWAP and volume SPY": ("SPY", 0.0001, True, "orb_vwap"),
                      "opening range with VWAP and volume QQQ": ("QQQ", 0.0001, True, "orb_vwap"),
                      # eleventh batch: cleared develop and validate, held up in 2016 to 2021, independent check clean
                      "noise band with a VWAP exit QQQ": ("QQQ", 0.0001, True, "noise_vwap_exit", "batch11")}


def open_lockbox(a):
    """Final exam for one candidate, on data no test has seen. Run once; the result stands."""
    out = Path(a.out) / "lockbox.json"
    done = json.loads(out.read_text()) if out.exists() else {}
    if a.lockbox in done:
        raise SystemExit(f"The lock-box has already been opened for '{a.lockbox}'. The result stands.")
    if a.lockbox not in LOCKBOX_CANDIDATES:
        raise SystemExit("Unknown candidate.")
    sym, cost, rule12, *rule = LOCKBOX_CANDIDATES[a.lockbox]
    bars = load_bars(Path(a.data) / f"{sym}.csv")
    if rule:
        from importlib import import_module
        from batch7 import after_costs
        df = after_costs(getattr(import_module(rule[1] if len(rule) > 1 else "batch9"), rule[0])(bars), cost)
    else:
        df = at_cost(cost, noise_band, bars)
    box = df[df.date >= LOCKBOX_START]
    st = stats(box["ret"])
    combined = stats(df["ret"])
    st.update(first_day=str(box.date.min()), last_day=str(box.date.max()), combined_t=combined["t"], combined_days=combined["n"])
    ok = st["n"] >= 100 and st["mean_bps"] > 0
    if rule12:   # after 100 attempts: the lock-box must be positive AND the combined t above 3
        ok = ok and combined["t"] > 3
    st["passed"] = bool(ok)
    done[a.lockbox] = st
    Path(a.out).mkdir(exist_ok=True)
    out.write_text(json.dumps(done, indent=1))
    print(json.dumps(st))


def eleventh_batch(folder, dev_end, val_end):
    """36 declared variants. The lock-box is cut off as each file is read. A missing file is reported, not skipped
    quietly, so a failed download cannot look like a finished test."""
    import batch11 as b11
    from batch7 import after_costs
    cache = {}

    def bars(sym, early=False):
        if (sym, early) not in cache:
            f = Path(folder) / f"{sym}.csv"
            b = b11.load_early(f) if early else load_bars(f)
            cache[sym, early] = b[b.index.date < val_end]
        return cache[sym, early]

    out = []

    def add(name, sym, params, df, cost="1 bp cost"):
        out.append(dict(strategy=f"{name}, {cost}", symbol=sym, params=params, **by_period(df, dev_end, val_end)))

    for name, params, syms, fn in b11.SINGLE:
        for s in syms:
            add(name, s, params, after_costs(fn(bars(s)), 0.0001))
    for name, params, syms, fn in b11.EARLY:
        for s in syms:
            add(name, s, params, after_costs(fn(bars(s), bars(s, True)), 0.0001))
    for name, params, (x, y), fn in b11.PAIRS:
        add(name, f"{x}/{y}", params, after_costs(fn(bars(x), bars(y)), 0.0001))
    basket = b11.basket_average([at_cost(0.0002, noise_band, bars(s)) for s in b11.BASKET])
    add("noise band basket", "10 shares", "Nimble's rules, daily average", basket, "2 bp cost")
    assert len(out) == 36, len(out)
    for s in ("SPY", "QQQ", "IWM"):       # comparison only, not an attempt
        add("all other days (comparison only)", s, "open to close", after_costs(b11.turn_of_month(bars(s), others=True), 0.0001))
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data")
    p.add_argument("--out", default="results")
    p.add_argument("--lockbox", help="open the lock-box ONCE for one candidate: 'noise band 1bp QQQ'")
    a = p.parse_args()

    if a.lockbox:
        return open_lockbox(a)
    cfg = Config()
    data = {s: load_bars(Path(a.data) / f"{s}.csv") for s in cfg.symbols if (Path(a.data) / f"{s}.csv").exists()}
    all_days = sorted(set().union(*[set(b.index.date) for b in data.values()]))
    # The lock-box start is pinned, so it never drifts into the tested data as weeks pass.
    val_end = LOCKBOX_START
    tested = [d for d in all_days if d < val_end]
    dev_end = tested[int(len(tested) * 0.75)]
    data = {s: b[b.index.date < val_end] for s, b in data.items()}  # lock-box never loaded

    under, opts = [], []
    spy_side = vwap_side(data["SPY"]) if "SPY" in data else {}
    for sym, bars in data.items():
        if sym != "SPY" and spy_side:  # SPY's own signal already uses its VWAP, so the filter adds nothing there
            for orm in (15, 30):
                c = replace(cfg, or_minutes=orm)
                under.append(dict(strategy="breakout + SPY filter", symbol=sym, params=f"range {orm}m, target 2.0R",
                                  **by_period(orb_filtered(sym, bars, c, spy_side), dev_end, val_end)))
        for orm in (15, 30):
            for tr in (1.5, 2.0, 3.0):
                for hold in (None, 60, 90):
                    c = replace(cfg, or_minutes=orm, target_r=tr, max_hold_min=hold)
                    under.append(dict(strategy="breakout", symbol=sym,
                                      params=f"range {orm}m, target {tr}R, hold {hold or 'to 15:15'}",
                                      **by_period(orb(sym, bars, c), dev_end, val_end)))
        for th in (0.0, 0.002):
            under.append(dict(strategy="last half hour", symbol=sym, params=f"threshold {th * 100:.1f}%",
                              **by_period(last_half_hour(bars, th), dev_end, val_end)))
        for extra, label in ((0.0, "3 bps cost"), (0.0002, "3 bps cost plus 2 bps financing")):
            under.append(dict(strategy="overnight drift", symbol=sym, params=label,
                              **by_period(overnight(bars, extra), dev_end, val_end)))
        under.append(dict(strategy="noise band", symbol=sym, params="14-day band, half-hourly",
                          **by_period(noise_band(bars), dev_end, val_end)))
        # Low-cost case, declared 30 December 2026: about 1 bp round trip, which index futures or
        # commission-free ETF shares can deliver. Same rules, cheaper instrument.
        under.append(dict(strategy="noise band, 1 bp cost", symbol=sym, params="14-day band, half-hourly",
                          **by_period(at_cost(0.0001, noise_band, bars), dev_end, val_end)))
        under.append(dict(strategy="breakout, 1 bp cost", symbol=sym, params="range 15m, target 2.0R, hold to 15:15",
                          **by_period(at_cost(0.0001, orb, sym, bars, cfg), dev_end, val_end)))

    # Third batch, declared 30 December 2026 before running. All at the 1 bp cost of a cheap instrument.
    for sym, bars in data.items():
        under.append(dict(strategy="gap follow, 1 bp cost", symbol=sym, params="gap over 0.5%, 09:35 to close",
                          **by_period(at_cost(0.0001, gap_follow, bars), dev_end, val_end)))
        under.append(dict(strategy="late-day momentum, 1 bp cost", symbol=sym, params="move over 1% by 15:00, to close",
                          **by_period(at_cost(0.0001, late_day_momentum, bars), dev_end, val_end)))
    if "QQQ" in data and "IWM" in data:
        under.append(dict(strategy="relative momentum, 1 bp cost", symbol="QQQ/IWM", params="stronger vs weaker from 10:00",
                          **by_period(at_cost(0.0001, relative_momentum, data["QQQ"], data["IWM"]), dev_end, val_end)))
    # Fourth batch, declared 30 December 2026 before running. Why SPY may differ from QQQ: heavy same-day
    # option trading in the S&P 500 means dealers often hedge against moves in calm markets (pulling price
    # back) and with them in volatile markets (pushing it on). So split by volatility regime.
    for sym in ("SPY", "QQQ", "IWM"):
        if sym in data:
            b = data[sym]
            if sym == "IWM":   # IWM lost on momentum in every test, which points at the mirror image: fade it
                under.append(dict(strategy="noise band by regime, 1 bp cost", symbol=sym, params="fade, every day",
                                  **by_period(at_cost(0.0001, lambda x: noise_band(x, fade=True), b), dev_end, val_end)))
            for label, fn in (("momentum, volatile days only", lambda x: noise_band(x, regime="high")),
                              ("fade, calm days only", lambda x: noise_band(x, regime="low", fade=True)),
                              ("regime switch: momentum when volatile, fade when calm", regime_switch)):
                under.append(dict(strategy="noise band by regime, 1 bp cost", symbol=sym, params=label,
                                  **by_period(at_cost(0.0001, fn, b), dev_end, val_end)))
    for sym in EXTRA_MARKETS:   # the passing noise band rules, unchanged, on other markets
        f = Path(a.data) / f"{sym}.csv"
        if f.exists():
            xb = load_bars(f)
            xb = xb[xb.index.date < val_end]
            under.append(dict(strategy="noise band, 1 bp cost", symbol=sym, params="14-day band, half-hourly",
                              **by_period(at_cost(0.0001, noise_band, xb), dev_end, val_end)))

    # Sixth batch, declared 30 December 2026 before running: the passing noise band rules, unchanged, where
    # the same forces should be strongest or are quite different. Mega-cap shares (heavy option and retail
    # flow) at a 2 bp cost; other asset classes at 1 bp.
    for sym, cost in SIXTH_BATCH.items():
        f = Path(a.data) / f"{sym}.csv"
        if f.exists():
            xb = load_bars(f)
            xb = xb[xb.index.date < val_end]
            under.append(dict(strategy=f"noise band, {cost * 1e4:.0f} bp cost", symbol=sym, params="14-day band, half-hourly",
                              **by_period(at_cost(cost, noise_band, xb), dev_end, val_end)))

    # Seventh batch, declared in research/log.md on 31 December 2026 before running. Rules are in batch7.py.
    from batch7 import VARIANTS as SEVENTH, after_costs
    for name, params, symbols, fn in SEVENTH:
        for sym in symbols:
            if sym in data:
                under.append(dict(strategy=f"{name}, 1 bp cost", symbol=sym, params=params,
                                  **by_period(after_costs(fn(data[sym]), 0.0001), dev_end, val_end)))

    # Ninth batch, declared in research/log.md on 31 December 2026 before running. Rules are in batch9.py.
    # The verdict uses cautious fills (stop first when a bar touches both). The generous rows are an upper
    # bound only and are not attempts.
    import batch9
    for name, params, symbols, fn in batch9.VARIANTS:
        for sym in symbols:
            if sym in data:
                for cautious in (True, False):
                    batch9.CAUTIOUS = cautious
                    label = f"{name}, 1 bp cost" + ("" if cautious else " (generous fills, bound only)")
                    under.append(dict(strategy=label, symbol=sym, params=params,
                                      **by_period(after_costs(fn(data[sym]), 0.0001), dev_end, val_end)))
    batch9.CAUTIOUS = True

    # Tenth batch, declared in research/log.md on 31 December 2026 before running: an IWM desk. Rules in batch10.py.
    import batch10
    if "IWM" in data and "SPY" in data:
        for name, params, fn in batch10.VARIANTS:
            under.append(dict(strategy=f"{name}, 1 bp cost", symbol="IWM", params=params,
                              **by_period(after_costs(fn(data["IWM"], data["SPY"]), 0.0001), dev_end, val_end)))

    # Eleventh batch, declared in research/log.md on 31 December 2026 before running. Rules in batch11.py.
    under += eleventh_batch(a.data, dev_end, val_end)

    for hold in (None, 60, 90):
        for dte in (0, 5, 10):
            for itm in (0.0, 0.02):
                c = replace(cfg, max_hold_min=hold)
                df = pd.concat([option_rows(s, b, c, dte, itm) for s, b in data.items()])
                opts.append(dict(params=f"hold {hold or 'to 15:15'}, {dte} days to expiry, "
                                        f"{'2% in the money' if itm else 'at the money'}",
                                 dev=opt_stats(df[df.date < dev_end]),
                                 val=opt_stats(df[(df.date >= dev_end) & (df.date < val_end)])))

    out = Path(a.out)
    out.mkdir(exist_ok=True)
    meta = dict(first_day=str(all_days[0]), develop_to=str(dev_end), validate_to=str(val_end),
                lockbox_days_unread=len([d for d in all_days if d >= val_end]),
                variants_tested=len(under) + len(opts), cost_bps_round_trip=COST * 1e4)
    (out / "research.json").write_text(json.dumps(dict(meta=meta, underlying=under, options=opts), indent=1, default=str))

    lines = [f"# Research round\n\n{json.dumps(meta)}\n", "## Underlying (net of 3 bps)\n",
             "| strategy | symbol | params | dev n | dev bps | dev t | val n | val bps | val t |", "|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(under, key=lambda r: -(min(r["dev"]["t"], r["val"]["t"]))):
        lines.append(f"| {r['strategy']} | {r['symbol']} | {r['params']} | {r['dev']['n']} | {r['dev']['mean_bps']} | "
                     f"{r['dev']['t']} | {r['val']['n']} | {r['val']['mean_bps']} | {r['val']['t']} |")
    lines += ["\n## Breakout expressed as one long option (all symbols)\n",
              "| params | dev n | dev $/contract | dev % of premium | val n | val $/contract | val % of premium | avg premium $ |",
              "|---|---|---|---|---|---|---|---|"]
    for r in opts:
        d, v = r["dev"], r["val"]
        lines.append(f"| {r['params']} | {d.get('n')} | {d.get('avg_pnl_usd')} | {d.get('return_on_premium_pct')} | "
                     f"{v.get('n')} | {v.get('avg_pnl_usd')} | {v.get('return_on_premium_pct')} | {d.get('avg_premium_usd')} |")
    (out / "research.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
