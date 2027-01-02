"""Frost's floor watch: while the session runs, check every five minutes that what the broker's account holds is
exactly what the elves' own records add up to.

    python -u floor_watch.py --until 15:08

Sixteen elves share one paper account, and several trade the same fund (QQQ: Nimble, Dash, Dart, Pogo). Each keeps
its own record of what it holds. If the account and the records ever disagree, an order has gone astray, been
doubled or been netted away. The audit finds that after the close; this finds it within ten minutes.

It places no orders. A difference must show on two checks in a row before it is reported, because a fill and its
record can be a few seconds apart. Then it alerts once for that fund.

Rule 21 (Mark, 2 January 2027) gives it one power: to halt NEW trades for the rest of the day by writing
state/halt_new.json, which every elf reads before it opens a trade. It does so when (a) all elves together are down
more than 2% of the money at work, or (b) a difference has stood for three checks running (15 minutes). Open trades
are never touched: they run on and close by their own rules. If this script fails, the session is not affected.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import paper_bot as pb

EVERY = 300
DESK_STOP = 0.02          # rule 21: all elves together down this share of the money at work, no new trades today
HALT_AFTER = 3            # rule 21: a difference standing for this many checks running (15 minutes) halts new trades


def money_at_work(cfg=None):
    """The pots of the elves the master cleared today, added up."""
    from engine import Config
    cfg = cfg or Config()
    try:
        allowed = json.loads(Path("state/today.json").read_text()).get("allowed", [])
    except Exception:
        allowed = []
    return sum(pb.current_pot(cfg, b) for b in allowed)


def desk_day(broker):
    """What the whole account has made or lost since yesterday's close, in USD."""
    a = broker.trading.get_account()
    return float(a.equity) - float(a.last_equity)


def recorded(folder="state"):
    """({fund: net shares the elves' records say are held}, how many elves are in a share trade, unreadable files)."""
    net, holders, bad = {}, 0, []
    for f in sorted(Path(folder).glob("open_*.json")):
        try:
            p = json.loads(f.read_text())
            if not p or str(p.get("strike", "0")) not in ("0", "0.0", ""):
                continue                                   # an option trade: not part of the share count
            side = str(p.get("label") or p.get("side") or "").lower()
            n = float(p.get("contracts", 0))
            if side not in ("long", "short") or n <= 0:
                continue
            net[p["symbol"]] = net.get(p["symbol"], 0.0) + (n if side == "long" else -n)
            holders += 1
        except Exception:
            bad.append(f.name)
    keep = pb.swing_holdings(folder)
    if keep is None:
        bad.append("a swing record")
    for sym, n in (keep or {}).items():
        net[sym] = net.get(sym, 0.0) + n
        holders += 1
    return {s: q for s, q in net.items() if abs(q) > 1e-9}, holders, bad


def account(broker):
    """{fund: signed shares} the broker's account holds now. Options are left out."""
    out = {}
    for p in broker.trading.get_all_positions():
        if pb.parse_occ(p.symbol):
            continue
        q = abs(float(p.qty))
        out[p.symbol] = -q if "short" in str(p.side).lower() else q
    return out


def differences(want, have):
    return {s: (want.get(s, 0.0), have.get(s, 0.0)) for s in sorted(set(want) | set(have))
            if abs(want.get(s, 0.0) - have.get(s, 0.0)) > 1e-6}


def watch(broker, until: str, say=print, alert=None, every=EVERY):
    alert = alert or pb.notify
    last, told, checks, found, run_of = {}, set(), 0, 0, {}
    end = pb.at(broker, until)
    today = f"{broker.now():%Y-%m-%d}"

    def halt(reason):
        if not pb.halted(today):
            pb.halt_new(reason, today, f"{broker.now():%H:%M}")
            text = f"Desk halted for new trades today (rule 21): {reason}. Open trades run on and close as normal."
            say(f"{broker.now():%H:%M} NY | FLOOR WATCH {text}")
            alert(text)

    while broker.now() < end:
        try:
            want, holders, bad = recorded()
            diff = differences(want, account(broker))
        except Exception as e:
            say(f"{broker.now():%H:%M} NY | floor watch could not check: {type(e).__name__} {str(e)[:100]}")
            broker.sleep(every)
            continue
        checks += 1
        try:                                                                # the whole-desk daily stop
            pnl, base = desk_day(broker), money_at_work()
            if base > 0 and pnl <= -DESK_STOP * base:
                halt(f"all elves together are down USD {-pnl:,.0f}, more than {DESK_STOP:.0%} of the USD {base:,.0f} at work")
        except Exception as e:
            say(f"{broker.now():%H:%M} NY | floor watch could not read the day's result: {type(e).__name__} {str(e)[:80]}")
        standing = {s: v for s, v in diff.items() if last.get(s) == v}      # the same difference twice running
        run_of = {s: run_of.get(s, 1) + 1 for s in standing}
        for s, n in run_of.items():
            if n >= HALT_AFTER:
                w, h = standing[s]
                halt(f"the account holds {h:g} {s} but the elves' records add up to {w:g}, for {n} checks running")
        for s, (w, h) in standing.items():
            if s not in told:
                told.add(s)
                found += 1
                text = (f"Floor watch: the account holds {h:g} {s} but the elves' records add up to {w:g}. "
                        f"Seen on two checks five minutes apart. No order has been placed by the watch.")
                say(f"{broker.now():%H:%M} NY | FLOOR WATCH {text}")
                alert(text)
        for name in bad:
            say(f"{broker.now():%H:%M} NY | floor watch: could not read {name}")
        if not diff:
            told.clear()
            say(f"{broker.now():%H:%M} NY | floor watch: {holders} elves in a share trade, account matches their records")
        last = diff
        broker.sleep(every)
    return dict(checks=checks, differences_reported=found)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--until", default="15:08")
    a = p.parse_args()
    if not os.environ.get("ALPACA_API_KEY") or not os.environ.get("ALPACA_SECRET_KEY"):
        raise SystemExit("Alpaca keys are not set.")
    b = pb.AlpacaBroker()
    if b.session() is None:
        print("floor watch: market closed today", flush=True)
    else:
        print("floor watch finished:", watch(b, a.until), flush=True)
