"""Open the lock-box ONCE for the five rules of batch 24 that cleared develop and validate on the long history:
the VIX spike on SPY, three falls and a bounce on SPY and QQQ, and the RSI bounce above the 200-day average on SPY
and QQQ. Record each verdict under rule 12.

    python -u lockbox24.py --out results

It refuses a rule already in results/lockbox.json. Before anything from 2026 is used, a second, separately written
version of each rule is run on the years already seen and must give the same trades.
Rule 12: develop t above 2.5 on 100 or more trades, validate positive, lock-box positive, t above 3 across all
three periods. Costs 5 bp before 2016 and 1 bp from 2016. Trades are dated by entry day.
"""
import argparse
import json
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from batch12 import stats
from batch22 import three_falls, vix_history, vix_spike
from batch24 import LOCKBOX_START, NEW_COST, OLD_COST, OURS_FROM, rsi_trend
from decades import fetch


def wilder(values, n):
    out, up, down, a, begun = [float("nan")] * len(values), 0.0, 0.0, 1.0 / n, False
    for i in range(1, len(values)):
        ch = values[i] - values[i - 1]
        if ch != ch:                                   # no reading yet
            continue
        if not begun:                                  # the first change starts the averages
            up, down, begun = max(ch, 0.0), max(-ch, 0.0), True
        else:
            up = a * max(ch, 0.0) + (1 - a) * up
            down = a * max(-ch, 0.0) + (1 - a) * down
        out[i] = 100.0 if down == 0 and up > 0 else float("nan") if down == 0 else 100.0 - 100.0 / (1.0 + up / down)
    return out


def walk(days, close, high, start, enter, leave):
    """Shared shape of these rules, written plainly: enter on day i, leave on the first later day that `leave` accepts."""
    out, i, last = [], start, len(close) - 1
    while i < last:
        if enter(i):
            j = i + 1
            while j < last and not leave(i, j):
                j += 1
            out.append((i, j))
            i = j + 1
        else:
            i += 1
    return out


def second_falls(d):
    days, c = list(d.index), [float(x) for x in d["close"]]
    out, i, last = [], 3, len(c) - 1
    while i < last:
        if c[i] < c[i - 1] and c[i - 1] < c[i - 2] and c[i - 2] < c[i - 3]:
            j = i + 1
            while j < last and (j - i) < 5 and not c[j] > c[j - 1]:
                j += 1
            out.append((days[i], c[j] / c[i] - 1.0, j - i))
            i = j + 1 if c[j] > c[j - 1] else j
        else:
            i += 1
    return out


def second_trend(d):
    days, c, h = list(d.index), [float(x) for x in d["close"]], [float(x) for x in d["high"]]
    r = wilder(c, 2)
    avg = [float("nan")] * len(c)
    for i in range(199, len(c)):
        avg[i] = sum(c[i - 199:i + 1]) / 200.0
    pairs = walk(days, c, h, 200, lambda i: r[i] == r[i] and r[i] < 15 and c[i] > avg[i], lambda i, j: c[j] > h[j - 1])
    return [(days[i], c[j] / c[i] - 1.0, j - i) for i, j in pairs]


def second_vix(d, vix):
    days, o, c, h = list(d.index), [float(x) for x in d["open"]], [float(x) for x in d["close"]], [float(x) for x in d["high"]]
    v, lastv = [], float("nan")
    for x in days:
        lastv = float(vix[x]) if x in vix.index and vix[x] == vix[x] else lastv
        v.append(lastv)
    r = wilder(v, 5)
    sig = [False] * len(v)
    for i in range(19, len(v)):
        w = v[i - 19:i + 1]
        sig[i] = all(x == x for x in w) and v[i] >= max(w) and r[i] == r[i] and r[i] > 70
    out, i = [], 20
    while i < len(c) - 2:
        if sig[i]:
            j = i + 1
            while j < len(c) - 1 and c[j] <= h[j - 1]:
                j += 1
            out.append((days[i + 1], c[j] / o[i + 1] - 1.0, j - i))
            i = j + 1
        else:
            i += 1
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="results")
    a = p.parse_args()
    book = Path(a.out) / "lockbox.json"
    opened = json.loads(book.read_text()) if book.exists() else {}
    data = {s: fetch(s) for s in ("SPY", "QQQ")}
    data = {s: x[[t < date(2027, 1, 1) for t in x.index]] for s, x in data.items()}
    vix = pd.Series(vix_history()).sort_index()
    rules = [("VIX spike SPY, long history", "SPY", lambda d: vix_spike(d, vix[[t <= d.index[-1] for t in vix.index]]),
              lambda d: second_vix(d, vix)),
             ("Three falls and a bounce SPY, long history", "SPY", three_falls, second_falls),
             ("Three falls and a bounce QQQ, long history", "QQQ", three_falls, second_falls),
             ("RSI bounce above the 200-day average SPY", "SPY", rsi_trend, second_trend),
             ("RSI bounce above the 200-day average QQQ", "QQQ", rsi_trend, second_trend)]
    for name, sym, rule, again in rules:
        if name in opened:
            print(name, "already opened; it opens once", flush=True)
            continue
        full = data[sym]
        seen = full[[x < LOCKBOX_START for x in full.index]]
        first, second = rule(seen), again(seen)
        same = len(first) == len(second) and all(r.date == g[0] and r.held == g[2] and abs(r.ret - g[1]) < 1e-9
                                                 for r, g in zip(first.itertuples(), second))
        check = dict(trades_first=len(first), trades_second=len(second), identical=bool(same))
        print(name, "independent check:", json.dumps(check), flush=True)
        if not same:
            print(name, "the two versions disagree. Lock-box NOT opened.", flush=True)
            continue
        tr = rule(full)
        cost = np.where([x < OURS_FROM for x in tr.date], OLD_COST, NEW_COST)
        net = tr["ret"].astype(float) - cost
        part = lambda lo, hi: net[[(lo is None or x >= lo) and (hi is None or x < hi) for x in tr.date]]
        dev, val, box = part(None, OURS_FROM), part(OURS_FROM, LOCKBOX_START), part(LOCKBOX_START, None)
        sd, sv, sb, sa = stats(dev), stats(val), stats(box), stats(net)
        in_box = tr[[x >= LOCKBOX_START for x in tr.date]]
        cc = full["close"].pct_change()
        usual = float(cc[[x >= LOCKBOX_START for x in cc.index]].mean())
        passed = bool(sd["t"] > 2.5 and sd["n"] >= 100 and sv["mean_bps"] > 0 and sb["mean_bps"] > 0 and sa["t"] > 3)
        rec = dict(sb, last_day=str(full.index[-1]), combined_t=sa["t"], combined_trades=sa["n"], passed=passed, develop=sd, validate=sv,
                   worst_trade_pct=round(float(in_box.ret.min() * 100), 2) if len(in_box) else None,
                   above_usual_bps=round(float((in_box.ret - NEW_COST - in_box.held * usual).mean() * 1e4), 1) if len(in_box) else None,
                   holds_overnight=True, independent_check=check, develop_from=str(tr.date.min()),
                   trades=[[str(r.date), round(float(r.ret) * 1e4, 1), int(r.held)] for r in in_box.itertuples()])
        opened[name] = rec
        print(name, json.dumps({k: v for k, v in rec.items() if k != "trades"}, default=float), flush=True)
    Path(a.out).mkdir(exist_ok=True)
    book.write_text(json.dumps(opened, indent=1, default=float))


if __name__ == "__main__":
    main()
