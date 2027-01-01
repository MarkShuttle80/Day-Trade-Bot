"""Older years: do the rules that look best since December 2021 also work from January 2016 to December 2021?

    python older_years.py --data data --out results

No test in this repo has read these years at 5-minute detail, so they are fresh evidence that costs no lock-box.
Rules run exactly as they stand. Declared in research/log.md before running. A rule "holds up" here if it makes
money after costs with a t-statistic above 1.65 (one chance in twenty of doing so with no edge). The result may
not be used to change a running elf's rules (rule 7), and holding up here is not a pass under rule 12.
"""
import argparse
import json
from datetime import date
from pathlib import Path

import batch9
import batch10
import batch11 as b11
from batch7 import after_costs
from engine import load_bars
from research import at_cost, noise_band, stats

BEFORE = date(2021, 12, 27)       # the first day any earlier test read


def candidates(d):
    """name -> function of the round-trip cost, giving one row per day."""
    return {
        "Noise band with a VWAP exit, QQQ": lambda c: after_costs(b11.noise_vwap_exit(d["QQQ"]), c),
        "Month-end rebalancing, SPY against TLT": lambda c: after_costs(b11.month_end_rebalance(d["SPY"], d["TLT"]), c),
        "Nimble (noise band, QQQ)": lambda c: at_cost(c, noise_band, d["QQQ"]),
        "Bell (opening range, SPY)": lambda c: after_costs(batch9.orb_vwap(d["SPY"]), c),
        "Dash (opening range, QQQ)": lambda c: after_costs(batch9.orb_vwap(d["QQQ"]), c),
        "Acorn (opening range, IWM)": lambda c: after_costs(batch10.unchanged(d["IWM"]), c),
        "Echo (opening range, IWM after SPY)": lambda c: after_costs(batch10.confirmed(d["IWM"], d["SPY"]), c),
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data")
    p.add_argument("--out", default="results")
    a = p.parse_args()
    d = {}
    for s in ("SPY", "QQQ", "TLT", "IWM"):
        b = load_bars(Path(a.data) / f"{s}.csv")
        d[s] = b[b.index.date < BEFORE]
        assert len(d[s]), f"no older bars for {s}"
    out = dict(meta={s: [str(b.index[0].date()), str(b.index[-1].date()), len(set(b.index.date))] for s, b in d.items()}, rules={})
    lines = ["# Older years, January 2016 to December 2021\n", json.dumps(out["meta"]) + "\n",
             "| Rule | Days | Average at 1 bp | t | Average at 2 bp | t | Holds up | By year at 1 bp (bps) |",
             "|---|---|---|---|---|---|---|---|"]
    for name, fn in candidates(d).items():
        one, two = fn(0.0001), fn(0.0002)
        s1, s2 = stats(one["ret"].astype(float)), stats(two["ret"].astype(float))
        years = {int(y): round(float(g["ret"].astype(float).mean()) * 1e4, 1) for y, g in one.groupby([x.year for x in one["date"]])}
        ok = bool(s1["mean_bps"] > 0 and s1["t"] > 1.65)
        out["rules"][name] = dict(at_1bp=s1, at_2bp=s2, by_year=years, holds_up=ok)
        lines.append(f"| {name} | {s1['n']} | {s1['mean_bps']} | {s1['t']} | {s2['mean_bps']} | {s2['t']} | {'yes' if ok else 'no'} | "
                     + ", ".join(f"{y}: {v:+}" for y, v in years.items()) + " |")
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "older_years.json").write_text(json.dumps(out, indent=1))
    (Path(a.out) / "older_years.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
