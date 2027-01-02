"""Luck check: is a pass real, or the lucky one out of many attempts?

Runs six checks on a strategy that has ALREADY had its lock-box opened. It reads the whole history,
so it must never be used on an idea whose lock-box is still shut, and nothing it shows may be used
to change a bot's rules. It tests the result we have; it does not look for a better one.

  1. Selection   how high a t-statistic the best of N pure-chance ideas would show (N = attempts to date)
  2. Unseen year the lock-box on its own, the one test that was declared before it was read
  3. Placebo     the same rules on a coin-toss market (every 5-minute move keeps its size, direction random)
  4. Neighbours  nearby settings; a real edge is a plateau, a lucky one is a spike
  5. Spread      result by calendar year, and with the best days removed
  6. Bootstrap   resampled history: the range the true average could sit in

    python luck_check.py --data data --attempts 148 --out results
"""
from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd

import research
from engine import load_bars, synthetic_bars

CANDIDATES = {
    "noise-qqq": dict(elf="Nimble", symbol="QQQ", cost=0.0001, kind="noise", setting=14, neighbours=(7, 10, 20, 30)),
    "noise-tsla": dict(elf="Volt", symbol="TSLA", cost=0.0002, kind="noise", setting=14, neighbours=(7, 10, 20, 30)),
    "late-qqq": dict(elf="Dusk", symbol="QQQ", cost=0.0001, kind="late", setting=0.01,
                     neighbours=(0.005, 0.0075, 0.0125, 0.015)),
}
# Added 31 December 2026 after both had their lock-box opened (and passed) that morning.
CANDIDATES.update({
    "orb-vwap-spy": dict(elf="(unnamed) opening range SPY", symbol="SPY", cost=0.0001, kind="orb", setting=1.25,
                         neighbours=(1.0, 1.1, 1.5, 2.0)),
    "orb-vwap-qqq": dict(elf="(unnamed) opening range QQQ", symbol="QQQ", cost=0.0001, kind="orb", setting=1.25,
                         neighbours=(1.0, 1.1, 1.5, 2.0)),
})
# Added 1 January 2027 after both had their lock-box opened (and passed) that evening. The setting is the RSI level.
CANDIDATES.update({
    "bounce-spy": dict(elf="(unnamed) RSI bounce SPY", symbol="SPY", cost=0.0001, kind="bounce", setting=15,
                       neighbours=(10, 20, 25, 30)),
    "bounce-qqq": dict(elf="(unnamed) RSI bounce QQQ", symbol="QQQ", cost=0.0001, kind="bounce", setting=15,
                       neighbours=(10, 20, 25, 30)),
})
# Added 1 January 2027 after their lock-box was opened (QQQ passed, DIA passed narrowly). The setting is the level.
CANDIDATES.update({
    "ibs-qqq": dict(elf="(unnamed) bar strength QQQ", symbol="QQQ", cost=0.0001, kind="ibs", setting=0.10,
                    neighbours=(0.05, 0.15, 0.20, 0.25)),
    "ibs-dia": dict(elf="(unnamed) bar strength DIA", symbol="DIA", cost=0.0001, kind="ibs", setting=0.20,
                    neighbours=(0.10, 0.15, 0.25, 0.30)),
})
# Added 2 January 2027 after all five had their lock-box opened (and passed) that morning. Settings: the number of
# falls in a row; the RSI level; the RSI level of the fear gauge. On the overlap figures (results/overlap28.json) they
# are mostly Spring's and Pogo's own trades, so this is a check on the bounce idea, not on five separate elves.
CANDIDATES.update({
    "falls-spy": dict(elf="(unnamed) three falls SPY", symbol="SPY", cost=0.0001, kind="falls", setting=3, neighbours=(2, 4, 5)),
    "falls-qqq": dict(elf="(unnamed) three falls QQQ", symbol="QQQ", cost=0.0001, kind="falls", setting=3, neighbours=(2, 4, 5)),
    "trend-spy": dict(elf="(unnamed) RSI bounce above the 200-day average SPY", symbol="SPY", cost=0.0001, kind="trend",
                      setting=15, neighbours=(10, 20, 25, 30)),
    "trend-qqq": dict(elf="(unnamed) RSI bounce above the 200-day average QQQ", symbol="QQQ", cost=0.0001, kind="trend",
                      setting=15, neighbours=(10, 20, 25, 30)),
    "vix-spy": dict(elf="(unnamed) VIX spike SPY", symbol="SPY", cost=0.0001, kind="vix", setting=70, neighbours=(60, 65, 75, 80)),
})
DAILY_KINDS = ("bounce", "ibs", "falls", "trend", "vix")
VIX = {}                     # the fear gauge's closes, loaded once; in the placebo it is left as it was while prices are shuffled
COSTS = (0.0001, 0.0002, 0.0003)


def to_daily(bars):
    """Daily open, high and close from 5-minute bars, for rules that hold for days."""
    g = bars.groupby(bars.index.date)
    return pd.DataFrame(dict(open=g["open"].first(), high=g["high"].max(), low=g["low"].min(), close=g["close"].last()))


def shuffled_daily(d, rng):
    """Placebo for a rule that holds for days: every close-to-close move keeps its size, direction a coin toss. No
    drift, no bounce after a fall. Each day's open and high keep their distance from that day's close."""
    step = np.diff(np.log(d["close"].values))
    close = d["close"].iloc[0] * np.exp(np.concatenate([[0.0], np.cumsum(step * rng.choice([-1.0, 1.0], size=len(step)))]))
    k = close / d["close"].values
    return pd.DataFrame(dict(open=d["open"].values * k, high=d["high"].values * k, low=d["low"].values * k, close=close),
                        index=d.index)


def run(bars, kind, setting, cost):
    if kind == "bounce":   # one row per trade, dated by entry; `bars` is the daily frame from to_daily
        import batch22
        df = batch22.rsi_bounce(bars, below=setting)
        return df.assign(ret=df["ret"].astype(float) - cost)
    if kind == "ibs":
        import batch22
        df = batch22.ibs_bounce(bars, setting)
        return df.assign(ret=df["ret"].astype(float) - cost)
    if kind == "falls":
        import batch22
        df = batch22.three_falls(bars, falls=setting)
        return df.assign(ret=df["ret"].astype(float) - cost)
    if kind == "trend":
        import batch24
        df = batch24.rsi_trend(bars, below=setting)
        return df.assign(ret=df["ret"].astype(float) - cost)
    if kind == "vix":
        import batch22
        if "v" not in VIX:
            VIX["v"] = pd.Series(batch22.vix_history()).sort_index()
        df = batch22.vix_spike(bars, VIX["v"], above=setting)
        return df.assign(ret=df["ret"].astype(float) - cost)
    if kind == "orb":   # one row per day traded; the setting is the volume multiple
        import batch9
        from batch7 import after_costs
        return after_costs(batch9.orb_vwap(bars, volume_mult=setting), cost)
    fn = research.noise_band if kind == "noise" else research.late_day_momentum
    return research.at_cost(cost, fn, bars, setting)


def tstat(r):
    r = np.asarray(r, dtype=float)
    return 0.0 if len(r) < 5 or r.std(ddof=1) == 0 else float(r.mean() / (r.std(ddof=1) / math.sqrt(len(r))))


def best_by_luck(n, sims=20000, seed=7):
    """t-statistic of the best of n unrelated ideas with no edge at all: median and 95th percentile."""
    best = np.random.default_rng(seed).standard_normal((sims, n)).max(axis=1)
    return float(np.median(best)), float(np.quantile(best, 0.95))


def shuffled(bars, rng):
    """Placebo market: every 5-minute move keeps its size and its time of day, but its direction is a coin
    toss. Volatility is untouched and there is no trend to follow, so any profit left is the rules' own bias."""
    out = []
    for _, g in bars.groupby(bars.index.date):
        if len(g) != 78:
            continue
        o = g["open"].iloc[0]
        steps = np.diff(np.log(np.concatenate([[o], g["close"].values])))
        close = o * np.exp(np.cumsum(steps * rng.choice([-1.0, 1.0], size=78)))
        opens = np.concatenate([[o], close[:-1]])
        out.append(pd.DataFrame(dict(open=opens, high=np.maximum(opens, close), low=np.minimum(opens, close),
                                     close=close, volume=g["volume"].values), index=g.index))
    return pd.concat(out)


def check(name, c, bars, attempts, placebo_runs, seed=11):
    rng = np.random.default_rng(seed)
    mix = shuffled
    if c["kind"] in DAILY_KINDS:
        bars, mix = to_daily(bars), shuffled_daily
    df = run(bars, c["kind"], c["setting"], c["cost"])
    r = df["ret"].values
    out = dict(bot=name, elf=c["elf"], symbol=c["symbol"], days=int(len(r)), mean_bps=round(float(r.mean()) * 1e4, 2),
               t=round(tstat(r), 2), total_pct=round(r.sum() * 100, 1))

    med, p95 = best_by_luck(attempts)
    out["selection"] = dict(attempts=attempts, luck_median_t=round(med, 2), luck_95_t=round(p95, 2),
                            ok=bool(out["t"] > p95))

    lb = df.loc[df.date >= research.LOCKBOX_START, "ret"].values
    t_lb = tstat(lb)
    p_lb = 0.5 * math.erfc(t_lb / math.sqrt(2))
    out["unseen"] = dict(days=int(len(lb)), mean_bps=round(float(lb.mean()) * 1e4, 2) if len(lb) else 0.0,
                         t=round(t_lb, 2), chance_if_no_edge=round(p_lb, 3), ok=bool(p_lb < 0.05))

    fake = np.array([run(mix(bars, rng), c["kind"], c["setting"], c["cost"])["ret"].mean()
                     for _ in range(placebo_runs)])
    beat = float((fake >= r.mean()).mean())
    out["placebo"] = dict(runs=placebo_runs, placebo_mean_bps=round(fake.mean() * 1e4, 2),
                          share_beating_real=round(beat, 3), ok=bool(beat < 0.05))

    grid = []
    for s in sorted(set(c["neighbours"]) | {c["setting"]}):
        for cost in COSTS:
            x = run(bars, c["kind"], s, cost)["ret"].values
            grid.append(dict(setting=s, cost_bps=round(cost * 1e4), mean_bps=round(x.mean() * 1e4, 2),
                             t=round(tstat(x), 2)))
    near = [g for g in grid if g["setting"] != c["setting"] and g["cost_bps"] == round(c["cost"] * 1e4)]
    pos = sum(g["mean_bps"] > 0 for g in near)
    out["neighbours"] = dict(grid=grid, positive=pos, of=len(near), ok=bool(pos >= math.ceil(0.75 * len(near))))

    years = df.assign(year=[d.year for d in df.date]).groupby("year")["ret"].agg(["mean", "count"])
    years = [dict(year=int(y), mean_bps=round(m * 1e4, 2), days=int(n)) for y, (m, n) in years.iterrows() if n >= 20]
    k = max(1, round(0.01 * len(r)))
    trimmed = np.sort(r)[:-k]
    pos_years = sum(y["mean_bps"] > 0 for y in years)
    out["spread"] = dict(years=years, positive_years=pos_years, of=len(years), best_days_removed=int(k),
                         mean_bps_without_best=round(trimmed.mean() * 1e4, 2),
                         ok=bool(trimmed.mean() > 0 and pos_years >= math.ceil(0.6 * len(years))))

    block, n = 5, len(r)
    starts = rng.integers(0, n - block + 1, size=(4000, math.ceil(n / block)))
    idx = (starts[:, :, None] + np.arange(block)).reshape(4000, -1)[:, :n]
    means = r[idx].mean(axis=1)
    lo, hi = np.quantile(means, [0.05, 0.95])
    s60 = rng.integers(0, n - block + 1, size=(4000, 12))
    sixty = r[(s60[:, :, None] + np.arange(block)).reshape(4000, -1)].sum(axis=1)
    out["bootstrap"] = dict(low_bps=round(lo * 1e4, 2), high_bps=round(hi * 1e4, 2),
                            chance_average_not_positive=round(float((means <= 0).mean()), 3),
                            chance_60_sessions_lose=round(float((sixty < 0).mean()), 3), ok=bool(lo > 0))

    keys = ("selection", "unseen", "placebo", "neighbours", "spread", "bootstrap")
    out["passed"] = sum(out[k]["ok"] for k in keys)
    out["verdict"] = ("Luck unlikely" if out["passed"] >= 5 and out["placebo"]["ok"] else
                      "Luck not ruled out" if out["passed"] >= 3 else "Looks like luck")
    return out


def tick(ok):
    return "Pass" if ok else "Fail"


def report(results, attempts):
    L = ["# Luck check", "",
         f"Six checks on each bot that came out of research, against {attempts} attempts to date. "
         "Diagnostic only: it reads the already-opened lock-box and may not be used to change any rule.", ""]
    for o in results:
        s, u, p, nb, sp, b = (o[k] for k in ("selection", "unseen", "placebo", "neighbours", "spread", "bootstrap"))
        L += [f"## {o['elf']} ({o['bot']}, {o['symbol']}): {o['verdict']}, {o['passed']} of 6", "",
              f"All {o['days']} days: {o['mean_bps']} bps a day, t {o['t']}, total {o['total_pct']}%.", "",
              "| Check | Result | Verdict |", "|---|---|---|",
              f"| Selection | t {o['t']} against {s['luck_95_t']} needed to beat the best of {attempts} chance ideas "
              f"(typical lucky best: {s['luck_median_t']}) | {tick(s['ok'])} |",
              f"| Unseen year | {u['mean_bps']} bps over {u['days']} days, t {u['t']}; a no-edge rule does this well "
              f"{u['chance_if_no_edge']:.0%} of the time | {tick(u['ok'])} |",
              f"| Placebo | coin-toss market averages {p['placebo_mean_bps']} bps; {p['share_beating_real']:.1%} of "
              f"{p['runs']} beat the real result | {tick(p['ok'])} |",
              f"| Neighbours | {nb['positive']} of {nb['of']} nearby settings positive at the same cost | {tick(nb['ok'])} |",
              f"| Spread | {sp['positive_years']} of {sp['of']} years positive; {sp['mean_bps_without_best']} bps with the "
              f"best {sp['best_days_removed']} days removed | {tick(sp['ok'])} |",
              f"| Bootstrap | true average likely between {b['low_bps']} and {b['high_bps']} bps; "
              f"{b['chance_average_not_positive']:.0%} chance it is not positive | {tick(b['ok'])} |", "",
              f"If the edge is as measured, a 60-session paper test still ends in loss "
              f"{b['chance_60_sessions_lose']:.0%} of the time.", "",
              "By year: " + ", ".join(f"{y['year']} {y['mean_bps']} bps" for y in sp["years"]) + ".", "",
              "Nearby settings (bps a day, t): " + "; ".join(
                  f"{g['setting']} at {g['cost_bps']} bp {g['mean_bps']} ({g['t']})" for g in nb["grid"]) + ".", ""]
    return "\n".join(L)


def attempts_from_log(path="research/log.md"):
    m = re.search(r"Attempts to date:\s*(\d+)", Path(path).read_text()) if Path(path).exists() else None
    return int(m.group(1)) if m else 100


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data")
    p.add_argument("--out", default="results")
    p.add_argument("--long", default="data_long", help="folder of bars since 2016, for rules tested on that span")
    p.add_argument("--attempts", type=int, default=0)
    p.add_argument("--placebo", type=int, default=300)
    p.add_argument("--synthetic", action="store_true", help="code test on random data; results mean nothing")
    a = p.parse_args()
    attempts = a.attempts or attempts_from_log()
    results, cache = [], {}
    for name, c in CANDIDATES.items():
        if a.synthetic:
            bars = synthetic_bars(days=400, seed=3)
            if c["kind"] == "vix":       # a made-up fear gauge that rises when prices fall
                day = to_daily(bars)["close"]
                VIX["v"] = 20 * np.exp(-8 * np.log(day / day.shift(5)).fillna(0))
        else:
            f = Path(a.data) / f"{c['symbol']}.csv"
            if c["kind"] in DAILY_KINDS and (Path(a.long) / f"{c['symbol']}.csv").exists():
                f = Path(a.long) / f"{c['symbol']}.csv"       # this rule was tested from 2016
            if not f.exists():
                print(f"no data for {c['symbol']}, skipped")
                continue
            bars = cache.setdefault(str(f), load_bars(f))
        results.append(check(name, c, bars, attempts, a.placebo))
        print(f"{name}: {results[-1]['verdict']} ({results[-1]['passed']} of 6)")
    if a.synthetic:
        return
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "luck.json").write_text(json.dumps(dict(attempts=attempts, results=results), indent=1, default=float))
    (Path(a.out) / "luck.md").write_text(report(results, attempts))


if __name__ == "__main__":
    main()
