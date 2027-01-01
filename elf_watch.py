"""Elf watch: is an elf's edge fading, and when does its rule work? Diagnostic only.

    python elf_watch.py --data data --out results

It runs each share elf's rule UNCHANGED from January 2016 and reports:
  1. Health   the last 250 days it could trade against everything before them. "Weaker" if the last 250 days lost
              money, or fell short of the earlier average by more than chance explains (t below -1.65). "Faded" if both.
  2. Causes   results before and after costs by era, by how volatile the market was going in, by side, and on days
              with and without a same-day option expiry. The causes were declared in research/log.md before running.
Elves whose lock-box is still shut (Chip, Acorn, Echo) are cut off at 29 December 2025, so this never opens one.
Nothing here may change a running elf's rules (rule 7). A cause found here is a reason to declare a new idea.
"""
import argparse
import json
import math
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

import batch10
from batch7 import _days
from engine import load_bars
from research import LOCKBOX_START, at_cost, late_day_momentum, noise_band

ERA = date(2021, 12, 27)            # the first day the original tests read
RECENT = 250
# elf: (symbol, cost, lock-box already opened, rule before costs -> date, ret, trades)
ORB = lambda bars, d: batch10.unchanged(bars)
ELVES = {
    "Nimble": ("QQQ", 0.0001, True, "noise"),
    "Bell": ("SPY", 0.0001, True, ORB),
    "Dash": ("QQQ", 0.0001, True, ORB),
    # Dusk (QQQ, late-day) retired 1 January 2027
    "Volt": ("TSLA", 0.0002, True, "noise"),
    "Chip": ("SMH", 0.0001, False, "noise"),
    "Acorn": ("IWM", 0.0001, False, ORB),
    "Echo": ("IWM", 0.0001, False, lambda bars, d: batch10.confirmed(bars, d["SPY"])),
}


def results(bars, cost, rule, data):
    """One row per day: date, gross and net return."""
    if callable(rule):
        f = rule(bars, data)
        gross, net = f["ret"].astype(float), f["ret"].astype(float) - cost * f["trades"].astype(float)
    else:
        fn = noise_band if rule == "noise" else late_day_momentum
        f = at_cost(0.0, fn, bars)
        gross, net = f["ret"].astype(float), at_cost(cost, fn, bars)["ret"].astype(float)
    return pd.DataFrame(dict(date=f["date"].values, gross=gross.values, net=net.values))


def line(r):
    r = np.asarray(r, dtype=float)
    if len(r) < 5 or r.std(ddof=1) == 0:
        return dict(n=int(len(r)), bps=None, t=None)
    return dict(n=int(len(r)), bps=round(float(r.mean()) * 1e4, 2), t=round(float(r.mean() / r.std(ddof=1) * math.sqrt(len(r))), 2))


def gap_t(a, b):
    """Welch t of mean(a) - mean(b)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    if min(len(a), len(b)) < 5:
        return None
    se = math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    return round(float((a.mean() - b.mean()) / se), 2) if se else 0.0


def health(net):
    """Verdict from the last RECENT rows against the rest."""
    net = np.asarray(net, float)
    if len(net) < 2 * RECENT:
        return dict(verdict="Too short to judge")
    new, old = net[-RECENT:], net[:-RECENT]
    lost, short = new.mean() <= 0, gap_t(new, old) < -1.65
    return dict(verdict="Faded" if lost and short else "Weaker" if lost or short else "Steady",
                recent=line(new), earlier=line(old), gap_t=gap_t(new, old))


def expiry_day(d):
    """Did SPY or QQQ have an option expiring that day? Only used from May 2018 to 14 November 2022, when the
    answer was yes on Monday, Wednesday and Friday and no on Tuesday and Thursday (Cboe listed those two days for
    SPY and QQQ from 14 November 2022). A holiday can shift an expiry by a day; that is ignored."""
    return d.weekday() in (0, 2, 4)


def market_state(bars):
    """Per day, known before the open: 20-day average of the day's high-low range, as a share of price."""
    days = _days(bars)
    size = pd.Series([(g["high"].max() - g["low"].min()) / g["open"].iloc[0] for _, g in days], index=[d for d, _ in days])
    return size.rolling(20).mean().shift(1)


def causes(r, state, sym):
    old, new = r[r.date < ERA], r[r.date >= ERA]
    out = dict(eras={k: dict(gross=line(x.gross), net=line(x.net)) for k, x in (("2016 to 2021", old), ("since", new))})
    lo, hi = np.nanquantile(state, 1 / 3), np.nanquantile(state, 2 / 3)     # one set of cut-offs for all years
    s = r.date.map(state)
    out["calm_cut_pct"], out["wild_cut_pct"] = round(lo * 100, 2), round(hi * 100, 2)
    out["volatility"] = {}
    for era, keep in (("2016 to 2021", r.date < ERA), ("since", r.date >= ERA)):
        out["volatility"][era] = {k: line(r.net[keep & m]) for k, m in
                                  (("calm", s < lo), ("middle", (s >= lo) & (s < hi)), ("wild", s >= hi))}
    w = r[(r.date >= date(2018, 5, 1)) & (r.date < date(2022, 11, 14))]
    flag = np.array([expiry_day(d) for d in w.date], dtype=bool)
    if sym in ("SPY", "QQQ"):
        out["expiry"] = dict(yes=line(w.net[flag]), no=line(w.net[~flag]), gap_t=gap_t(w.net[flag], w.net[~flag]))
    out["years"] = {int(y): line(g.net)["bps"] for y, g in r.groupby([d.year for d in r.date])}
    return out


BOOK = ("Nimble", "Bell", "Dash")       # the elves that passed rule 12
SWING = ("Bounce SPY", "Bounce QQQ")    # passed rule 12 on 1 January 2027; holds for days, not yet an elf


def bounce_days(bars, ibs=None):
    """Daily results after costs of the RSI(2) bounce (or, with `ibs` set to a level, the internal bar strength
    rule), marked to each close while a trade is held."""
    import batch22
    from luck_check import to_daily
    d = to_daily(bars)
    days, c = list(d.index), d["close"].values
    pos = {x: i for i, x in enumerate(days)}
    net = np.zeros(len(days))
    for r in (batch22.rsi_bounce(d) if ibs is None else batch22.ibs_bounce(d, ibs)).itertuples():
        i = pos[r.date]
        for k in range(i + 1, i + r.held + 1):
            net[k] += c[k] / c[k - 1] - 1
        net[i + r.held] -= 0.0001
    return pd.DataFrame(dict(date=days, gross=net, net=net))


def one_book(rs, since=ERA, members=BOOK):
    """The desk as one book (engineering item L). Daily results after costs since `since`, a day with no trade
    counting as nil. Returns each elf and the equal-share book (mean, t, yearly Sharpe, deepest fall), plus how
    closely every pair of elves moves together on the days both could trade."""
    daily = {e: r[r.date >= since].set_index("date")["net"].astype(float) for e, r in rs.items()}
    cal = sorted(set().union(*[set(daily[e].index) for e in members if e in daily])) if any(e in daily for e in members) else []

    def row(s):
        s = np.asarray(s, float)
        if len(s) < 20 or s.std(ddof=1) == 0:
            return None
        eq = np.cumsum(s)
        return dict(bps=round(float(s.mean() * 1e4), 2), t=round(float(s.mean() / s.std(ddof=1) * math.sqrt(len(s))), 2),
                    sharpe=round(float(s.mean() / s.std(ddof=1) * math.sqrt(252)), 2), days=int(len(s)),
                    deepest_fall_pct=round(float((eq - np.maximum.accumulate(eq)).min() * 100), 2))
    full = {e: daily[e].reindex(cal).fillna(0.0) for e in members if e in daily}
    out = dict(since=str(since), members={e: row(v) for e, v in full.items()}, pairs={})
    if full:
        out["book"] = row(sum(full.values()) / len(full))
    names = list(daily)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            lo, hi = max(daily[a].index.min(), daily[b].index.min()), min(daily[a].index.max(), daily[b].index.max())
            days = sorted({d for d in set(daily[a].index) | set(daily[b].index) if lo <= d <= hi})
            x, y = daily[a].reindex(days).fillna(0.0), daily[b].reindex(days).fillna(0.0)
            if len(days) >= 60 and x.std() > 0 and y.std() > 0:
                out["pairs"][f"{a} and {b}"] = round(float(np.corrcoef(x, y)[0, 1]), 2)
    return out


def day_ranges(bars):
    days = _days(bars)
    return pd.Series([(g["high"].max() - g["low"].min()) / g["open"].iloc[0] for _, g in days], index=[d for d, _ in days])


def calm_scale(bars, recent=20, normal=250, floor=0.25):
    """Each day's size as a share of the pot, known before the open: the normal day range (median of the prior
    `normal` sessions) over the recent one (mean of the prior `recent`), never above 1 and never below `floor`.
    Smaller in wild markets, full size in calm ones. No borrowing."""
    r = day_ranges(bars)
    s = (r.rolling(normal).median().shift(1) / r.rolling(recent).mean().shift(1)).clip(lower=floor, upper=1.0)
    return s


def sizing(rs, data, since=ERA, members=BOOK):
    """Engineering item M and attempt S1. For each passed elf: the growth-optimal size (Kelly) as a multiple of the
    pot, a quarter of it, and the average of its worst 1% of days. Then the book with every elf sized by
    `calm_scale` on its own fund, against the book as it trades now. For information: no limit is changed here."""
    out, plain, scaled = dict(elves={}), {}, {}
    cal = sorted(set().union(*[set(rs[e][rs[e].date >= since].date) for e in members]))
    for e in members:
        r = rs[e][rs[e].date >= since].set_index("date")["net"].astype(float)
        full = r.reindex(cal).fillna(0.0)
        worst = np.sort(full.values)[:max(1, len(full) // 100)]
        kelly = float(full.mean() / full.var(ddof=1)) if full.var(ddof=1) > 0 else 0.0
        sc = calm_scale(data[ELVES[e][0]]).reindex(cal)
        out["elves"][e] = dict(kelly_times_pot=round(kelly, 1), quarter_kelly=round(kelly / 4, 1), now_times_pot=1.0,
                               worst_1pct_days_bps=round(float(worst.mean() * 1e4), 1), worst_day_bps=round(float(full.min() * 1e4), 1),
                               average_size=round(float(sc.fillna(1.0).mean()), 2))
        plain[e], scaled[e] = full, full * sc.fillna(1.0)

    def row(s):
        s = np.asarray(s, float)
        eq = np.cumsum(s)
        return dict(bps=round(float(s.mean() * 1e4), 2), t=round(float(s.mean() / s.std(ddof=1) * math.sqrt(len(s))), 2),
                    sharpe=round(float(s.mean() / s.std(ddof=1) * math.sqrt(252)), 2),
                    deepest_fall_pct=round(float((eq - np.maximum.accumulate(eq)).min() * 100), 2), days=int(len(s)))
    split = cal[int(len(cal) * 0.75)]
    a, b = sum(plain.values()) / len(members), sum(scaled.values()) / len(members)
    for name, s in (("as now", a), ("sized by calm", b)):
        out[name] = dict(all=row(s), develop=row(s[s.index < split]), validate=row(s[s.index >= split]))
    out["develop_to"] = str(split)
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data")
    p.add_argument("--out", default="results")
    a = p.parse_args()
    data = {s: load_bars(Path(a.data) / f"{s}.csv") for s in sorted({"SPY"} | {v[0] for v in ELVES.values()})}
    out, rs = {}, {}
    for elf, (sym, cost, opened, rule) in ELVES.items():
        d = data if opened else {k: b[b.index.date < LOCKBOX_START] for k, b in data.items()}
        r = rs[elf] = results(d[sym], cost, rule, d)
        out[elf] = dict(symbol=sym, first=str(r.date.min()), last=str(r.date.max()), lockbox_open=opened,
                        health=health(r.net), **causes(r, market_state(d[sym]), sym))
        print(elf, out[elf]["health"], flush=True)

    f = lambda x: "n/a" if not x or x["bps"] is None else f"{x['bps']:+.1f} (t {x['t']:.1f}, {x['n']})"
    L = ["# Elf watch\n", "Average basis points a day after costs, with the t-statistic and number of days. Diagnostic only.\n",
         "## Is anyone fading?\n", "| Elf | Verdict | Last 250 days | Everything before | Gap t | Data to |", "|---|---|---|---|---|---|"]
    for e, x in out.items():
        h = x["health"]
        L.append(f"| {e} | {h['verdict']} | {f(h.get('recent'))} | {f(h.get('earlier'))} | {h.get('gap_t')} | {x['last']} |")
    L += ["\n## Then and now\n", "| Elf | 2016 to 2021 before costs | after costs | Since, before costs | after costs |", "|---|---|---|---|---|"]
    for e, x in out.items():
        o, n = x["eras"]["2016 to 2021"], x["eras"]["since"]
        L.append(f"| {e} | {f(o['gross'])} | {f(o['net'])} | {f(n['gross'])} | {f(n['net'])} |")
    L += ["\n## By how volatile the market was going in\n", "| Elf | Years | Calm | Middle | Wild |", "|---|---|---|---|---|"]
    for e, x in out.items():
        for era, v in x["volatility"].items():
            L.append(f"| {e} | {era} | {f(v['calm'])} | {f(v['middle'])} | {f(v['wild'])} |")
    L += ["\n## Same-day option expiry, May 2018 to 13 November 2022\n", "| Elf | Expiry days | Other days | Gap t |", "|---|---|---|---|"]
    for e, x in out.items():
        if "expiry" in x:
            L.append(f"| {e} | {f(x['expiry']['yes'])} | {f(x['expiry']['no'])} | {x['expiry']['gap_t']} |")
    L += ["\n## By year\n"] + [f"- {e}: " + ", ".join(f"{y} {v}" for y, v in x["years"].items()) for e, x in out.items()]
    rs["Bounce SPY"], rs["Bounce QQQ"] = bounce_days(data["SPY"]), bounce_days(data["QQQ"])
    rs["Bar strength QQQ"] = bounce_days(data["QQQ"], ibs=0.10)      # for the overlap table only
    book = one_book(rs)
    wide = one_book(rs, members=BOOK + SWING)
    g = lambda x: "n/a" if not x else f"{x['bps']:+.2f} | {x['t']} | {x['sharpe']} | {x['deepest_fall_pct']}% | {x['days']}"
    L += ["\n## The desk as one book\n", f"The elves that passed rule 12, each with a third of the pot, since {book['since']}. "
          "A day with no trade counts as nil. Back-test figures, which flatter: they include the years each rule was chosen on.\n",
          "| | Average bps a day | t | Yearly Sharpe | Deepest fall | Days |", "|---|---|---|---|---|---|"]
    L += [f"| {e} alone | {g(x)} |" for e, x in book["members"].items()] + [f"| One book | {g(book.get('book'))} |"]
    L += [f"| {e} alone | {g(x)} |" for e, x in wide["members"].items() if e in SWING]
    L += [f"| One book with the bounce rule, a fifth each | {g(wide.get('book'))} |"]
    out["_book_with_bounce"] = wide
    L += ["\n## Which elves are the same trade?\n", "How closely each pair's daily results move together: 1 is the same trade, "
          "0 is unrelated. Two elves above about 0.6 add little to each other.\n", "| Pair | Link |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in sorted(book["pairs"].items(), key=lambda kv: -kv[1])]
    out["_book"] = book
    sz = out["_sizing"] = sizing(rs, data)
    L += ["\n## Sizing (for information, no limit changed)\n", "Kelly is the size that grows the pot fastest if the back-test were the "
          "truth, as a multiple of the pot. It never is the truth, so a quarter of it is the usual ceiling.\n",
          "| Elf | Now | Kelly | Quarter Kelly | Worst 1% of days | Worst day |", "|---|---|---|---|---|---|"]
    L += [f"| {e} | 1.0x | {x['kelly_times_pot']}x | {x['quarter_kelly']}x | {x['worst_1pct_days_bps']:+} bps | {x['worst_day_bps']:+} bps |"
          for e, x in sz["elves"].items()]
    L += ["\n### S1: the book with each elf smaller in wild markets\n", f"Develop to {sz['develop_to']}.\n",
          "| Book | Period | Average bps a day | t | Yearly Sharpe | Deepest fall |", "|---|---|---|---|---|---|"]
    for name in ("as now", "sized by calm"):
        for per in ("develop", "validate", "all"):
            x = sz[name][per]
            L.append(f"| {name} | {per} | {x['bps']:+} | {x['t']} | {x['sharpe']} | {x['deepest_fall_pct']}% |")
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / "elf_watch.json").write_text(json.dumps(out, indent=1))
    (Path(a.out) / "elf_watch.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
