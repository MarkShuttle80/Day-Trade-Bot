"""Price check: compares the option prices the back-tests assume with real paper fills.

    python calibrate.py --data data      # writes state/calibration.md

For each fill it works out the volatility the market was actually charging and
compares it with the back-test's assumption (20-day realised volatility x iv_mult).
It reports and flags. It does not change the model by itself.
"""
import argparse
import csv
from pathlib import Path
from statistics import median

import pandas as pd

from engine import Config, MINUTES_PER_YEAR, bs_price, daily_iv, load_bars, minutes_to_expiry

MIN_FILLS, TOLERANCE = 20, 0.15


def implied_vol(price, spot, strike, t, r, call):
    lo, hi = 0.01, 5.0
    if price <= bs_price(spot, strike, t, lo, r, call) or price >= bs_price(spot, strike, t, hi, r, call):
        return None
    for _ in range(60):
        mid = (lo + hi) / 2
        if bs_price(spot, strike, t, mid, r, call) < price:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data")
    a = p.parse_args()
    cfg = Config()
    out = ["# Price check\n"]
    trades = list(csv.DictReader(open("logs/paper_trades.csv"))) if Path("logs/paper_trades.csv").exists() else []
    mults, rows = [], []
    rv = {}
    for sym in cfg.symbols:
        f = Path(a.data) / f"{sym}.csv"
        if f.exists():
            rv[sym] = daily_iv(load_bars(f), cfg) / cfg.iv_mult  # realised volatility known before each day
    for t in trades:
        if t["side"] not in ("call", "put"):
            continue  # spreads and share trades are not single-option fills
        sym, call = t["symbol"], t["side"] == "call"
        day = pd.Timestamp(t["date"]).date()
        base = rv.get(sym, {}).get(day) if sym in rv else None
        if base is None or base != base:
            continue
        for leg, tm, px, und in (("entry", t["entry_time"], t["option_entry"], t["underlying_entry"]),
                                 ("exit", t["exit_time"], t["option_exit"], t["underlying_exit"])):
            try:
                ts = pd.Timestamp(f"{t['date']} {tm}", tz="America/New_York")
                px, und, strike = float(px), float(und), float(t["strike"])
            except (ValueError, TypeError):
                continue
            tt = minutes_to_expiry(ts, cfg.dte) / MINUTES_PER_YEAR
            iv = implied_vol(px, und, strike, tt, cfg.risk_free, call) if tt > 0 else None
            if iv:
                model = bs_price(und, strike, tt, base * cfg.iv_mult, cfg.risk_free, call)
                mults.append(iv / base)
                rows.append((t["date"], sym, leg, px, round(model, 2), round(iv / base, 2)))

    if not rows:
        out.append("No usable fills yet. The check starts after the first paper trades.")
    else:
        m = median(mults)
        out.append(f"- Fills checked: {len(rows)}")
        out.append(f"- Back-tests assume option volatility of {cfg.iv_mult:.2f} x recent realised volatility.")
        out.append(f"- Real fills imply a median of **{m:.2f} x** (entries are bought at the ask and exits sold at the bid, "
                   "so the true mid sits between the two).")
        if len(rows) < MIN_FILLS:
            out.append(f"- Under {MIN_FILLS} fills: too few to judge. No action.")
        elif abs(m / cfg.iv_mult - 1) > TOLERANCE:
            out.append(f"- **MODEL NEEDS CORRECTING:** real prices differ from the assumption by {m / cfg.iv_mult - 1:+.0%}. "
                       "Past back-test results for option strategies should be re-run with the corrected figure.")
        else:
            out.append(f"- The assumption is within {TOLERANCE:.0%} of real prices. No change needed.")
        out.append("\n| Date | Symbol | Leg | Real price | Model price | Implied multiple |\n|---|---|---|---|---|---|")
        out += [f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} |" for r in rows[-12:]]
    Path("state").mkdir(exist_ok=True)
    Path("state/calibration.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
