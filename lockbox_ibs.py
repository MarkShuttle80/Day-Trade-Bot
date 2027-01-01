"""Open the lock-box ONCE for the internal bar strength rule on QQQ, DIA and SPY (batch 22, I9 to I11) and record
each verdict under rule 12.

    python -u lockbox_ibs.py --out results

It refuses a candidate already in results/lockbox.json. Before anything from the lock-box year is used, a second,
separately written version of the rule is run on the data already seen and must give the same trades.
Rule 12: develop t above 2.5 on 100 or more trades, validate positive, lock-box positive, and t above 3 across
all three periods together. Trades are dated by entry day.
"""
import argparse
import json
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from batch12 import stats
from batch19 import fetch
from batch22 import IBS, daily, ibs_bounce

LOCKBOX_START = date(2025, 12, 29)
COST = 0.0001
LEVEL = dict(IBS)
NAMES = {s: f"Internal bar strength {s}" for s in LEVEL}


def second_opinion(d, below, above=0.5):
    """The same rule written again with plain loops: [(entry day, return, sessions held)]."""
    rows = [(x, float(r.high), float(r.low), float(r.close)) for x, r in d.iterrows()]
    where = []
    for _, hi, lo, cl in rows:
        where.append(0.5 if hi - lo <= 0 else (cl - lo) / (hi - lo))
    out, i, last = [], 1, len(rows) - 1
    while i < last:
        if where[i] < below:
            j = i + 1
            while j < last and where[j] <= above:
                j += 1
            out.append((rows[i][0], rows[j][3] / rows[i][3] - 1.0, j - i))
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
    todo = [s for s in NAMES if NAMES[s] not in opened]
    if not todo:
        raise SystemExit("The lock-box has already been opened for all three. It opens once.")
    t = fetch(tuple(NAMES), last=datetime(2027, 1, 1, tzinfo=ZoneInfo("America/New_York")))
    log = {}
    for s in todo:
        full = daily(t[s])
        seen = full[[x < LOCKBOX_START for x in full.index]]
        seen_days = list(seen.index)
        dev_end = seen_days[int(len(seen_days) * 0.75)]

        # 1. Independent re-check on the data already seen. The lock-box year is not used yet.
        first, again = ibs_bounce(seen, LEVEL[s]), second_opinion(seen, LEVEL[s])
        same = len(first) == len(again) and all(r.date == g[0] and r.held == g[2] and abs(r.ret - g[1]) < 1e-12
                                                for r, g in zip(first.itertuples(), again))
        check = dict(trades_first=len(first), trades_second=len(again), identical=bool(same), develop_to=str(dev_end))
        print(s, "independent check:", json.dumps(check), flush=True)
        if not same:
            log[s] = check
            print(s, "the two versions disagree. Lock-box NOT opened.", flush=True)
            continue

        # 2. Open the lock-box.
        tr = ibs_bounce(full, LEVEL[s])
        net = tr["ret"].astype(float) - COST
        part = lambda lo, hi: net[[(lo is None or x >= lo) and (hi is None or x < hi) for x in tr.date]]
        dev, val, box = part(None, dev_end), part(dev_end, LOCKBOX_START), part(LOCKBOX_START, None)
        sd, sv, sb, sa = stats(dev), stats(val), stats(box), stats(net)
        passed = bool(sd["t"] > 2.5 and sd["n"] >= 100 and sv["mean_bps"] > 0 and sb["mean_bps"] > 0 and sa["t"] > 3)
        in_box = tr[[x >= LOCKBOX_START for x in tr.date]]
        cc = full["close"].pct_change()
        usual = float(cc[[x >= LOCKBOX_START for x in cc.index]].mean())
        rec = dict(sb, first_day=str(in_box.date.min()) if len(in_box) else None, last_day=str(full.index[-1]),
                   combined_t=sa["t"], combined_trades=sa["n"], passed=passed, develop=sd, validate=sv,
                   at_2bp=stats(box - 0.0001), worst_trade_pct=round(float(in_box.ret.min() * 100), 2) if len(in_box) else None,
                   average_sessions_held=round(float(in_box.held.mean()), 2) if len(in_box) else None,
                   longest_hold=int(in_box.held.max()) if len(in_box) else None,
                   market_usual_bps_a_session=round(usual * 1e4, 2),
                   above_usual_bps=round(float((in_box.ret - COST - in_box.held * usual).mean() * 1e4), 1) if len(in_box) else None,
                   holds_overnight=True, independent_check=check,
                   trades=[[str(r.date), round(float(r.ret) * 1e4, 1), int(r.held)] for r in in_box.itertuples()])
        opened[NAMES[s]] = rec
        print(NAMES[s], json.dumps(rec, default=float), flush=True)
    Path(a.out).mkdir(exist_ok=True)
    book.write_text(json.dumps(opened, indent=1, default=float))
    if log:
        (Path(a.out) / "lockbox_ibs_check.json").write_text(json.dumps(log, indent=1))


if __name__ == "__main__":
    main()
