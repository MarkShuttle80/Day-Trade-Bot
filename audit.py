"""Daily audit: what the broker recorded against what the bots logged. Read-only on the paper account.

    python audit.py --date 2026-12-30 --out results

1. Lists every order the Alpaca paper account holds for the day (multi-leg orders shown leg by leg).
2. Reconciles: each logged trade should have matching fills (symbol and quantity), and every filled
   order should belong to a logged trade or be a recorded close-out.
3. Confirms the account is flat now.
It never places, changes or cancels an order.
"""
from __future__ import annotations

import argparse
import csv
import os
import traceback
from collections import defaultdict
from datetime import datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")


def underlying(symbol: str) -> str:
    """QQQ261230P00673000 -> QQQ; shares pass through."""
    i = next((k for k, ch in enumerate(symbol) if ch.isdigit()), len(symbol))
    return symbol[:i] if len(symbol) > 10 else symbol


def flatten_orders(orders):
    rows = []
    for o in orders:
        legs = getattr(o, "legs", None) or []
        if legs:
            for leg in legs:
                rows.append((o, leg))
        else:
            rows.append((o, o))
    out = []
    for parent, o in rows:
        filled = float(o.filled_qty or 0)
        out.append(dict(
            submitted=parent.submitted_at.astimezone(NY).strftime("%H:%M:%S") if parent.submitted_at else "",
            filled_at=o.filled_at.astimezone(NY).strftime("%H:%M:%S") if o.filled_at else "",
            symbol=o.symbol or "", side=str(getattr(o.side, "value", o.side) or ""),
            qty=float(o.qty or 0), filled=filled,
            price=float(o.filled_avg_price) if o.filled_avg_price else None,
            status=str(getattr(o.status, "value", o.status)), kind=str(getattr(o.order_type, "value", o.order_type) or "")))
    return sorted(out, key=lambda r: (r["submitted"], r["symbol"]))


def reconcile(orders, trades):
    """Compare filled quantity by underlying with what the logged trades imply (entry plus exit)."""
    filled = defaultdict(float)
    for o in orders:
        if o["filled"] > 0:
            filled[underlying(o["symbol"])] += o["filled"]
    logged = defaultdict(float)
    for t in trades:
        legs = 4 if t["side"] == "condor" else 2 if "spread" in t["side"] else 1
        logged[t["symbol"]] += 2 * legs * float(t["contracts"])     # in and out
    notes = []
    for sym in sorted(set(filled) | set(logged)):
        f, l = filled.get(sym, 0.0), logged.get(sym, 0.0)
        if abs(f - l) < 1e-6:
            notes.append((sym, f, l, "matches"))
        elif l == 0:
            notes.append((sym, f, l, "FILLS WITH NO LOGGED TRADE"))
        elif f == 0:
            notes.append((sym, f, l, "LOGGED TRADE WITH NO FILLS"))
        else:
            notes.append((sym, f, l, "quantities differ"))
    return notes


def fill_quality(day):
    """What share orders paid against the price each elf expected, from logs/fills.csv."""
    f = Path("logs/fills.csv")
    rows = [r for r in csv.DictReader(f.open()) if r["date"] == str(day)] if f.exists() else []
    L = ["", "## Fill quality (share orders)", ""]
    if not rows:
        return L + ["No share fills logged today."]
    names = {}
    try:
        import json
        names = {b["id"]: b.get("elf", b["id"]) for b in json.loads(Path("bots/registry.json").read_text())["bots"]}
    except Exception:
        pass
    by = defaultdict(list)
    for r in rows:
        by[r["bot"]].append(float(r["slip_bps"]))
    every = [x for v in by.values() for x in v]
    avg = sum(every) / len(every)
    L += [f"**Average slip {avg:+.2f} bps a fill over {len(every)} fills, so about {2 * avg:+.2f} bps a round trip. "
          f"The rules were tested at 1 bp a round trip (2 bp for Volt).** Positive means the fill was worse than expected.", "",
          "| Elf | Fills | Average slip (bps) | Worst (bps) |", "|---|---|---|---|"]
    L += [f"| {names.get(b, b)} | {len(v)} | {sum(v) / len(v):+.2f} | {max(v):+.2f} |" for b, v in sorted(by.items())]
    L += ["", "| Time | Elf | Order | Expected | Paid | Slip (bps) |", "|---|---|---|---|---|---|"]
    L += [f"| {r['time']} | {names.get(r['bot'], r['bot'])} | {r['kind']} {r['qty']} {r['symbol']} | {r['ref_px']} | {r['fill_px']} | {float(r['slip_bps']):+.2f} |"
          for r in rows]
    return L


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--date", default="")
    p.add_argument("--out", default="results")
    p.add_argument("--strict", action="store_true", help="exit 1 on a mismatch or an open position, to raise the alert")
    a = p.parse_args()
    problem = False
    day = datetime.strptime(a.date, "%Y-%m-%d").date() if a.date else datetime.now(NY).date()
    Path(a.out).mkdir(exist_ok=True)
    report = Path(a.out) / "audit.md"
    L = [f"# Audit for {day}", "", "Read-only check of the Alpaca paper account against the bots' own log.", ""]
    try:
        from alpaca.trading.client import TradingClient
        from alpaca.trading.enums import QueryOrderStatus
        from alpaca.trading.requests import GetOrdersRequest
        tc = TradingClient(os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"], paper=True)
        start = datetime.combine(day, time(0, 0), NY)
        raw = tc.get_orders(GetOrdersRequest(status=QueryOrderStatus.ALL, after=start, until=start + timedelta(days=1),
                                             limit=500, nested=True))
        orders = flatten_orders(raw)
        trades = [r for r in csv.DictReader(open("logs/paper_trades.csv")) if r["date"] == str(day)] \
            if Path("logs/paper_trades.csv").exists() else []
        positions = tc.get_all_positions()
        acct = tc.get_account()
        rec = reconcile(orders, trades)
        bad = [r for r in rec if r[3] != "matches"]
        problem = bool(bad) or bool(positions)
        L += [f"**Result: {'all fills match the log' if not bad else str(len(bad)) + ' item(s) to look at'}.** "
              f"{len(raw)} orders, {sum(o['filled'] > 0 for o in orders)} filled legs, {len(trades)} logged trades. "
              f"Open positions now: {len(positions)}. Account equity USD {float(acct.equity):,.2f}.", "",
              "## Reconciliation by underlying", "", "| Underlying | Filled quantity | Logged (in and out) | Verdict |", "|---|---|---|---|"]
        L += [f"| {s} | {f:g} | {l:g} | {v} |" for s, f, l, v in rec] or ["| none | 0 | 0 | nothing traded |"]
        L += ["", "## Every order", "", "| Sent | Filled | Symbol | Side | Qty | Filled qty | Price | Status | Type |", "|---|---|---|---|---|---|---|---|---|"]
        L += [f"| {o['submitted']} | {o['filled_at']} | {o['symbol']} | {o['side']} | {o['qty']:g} | {o['filled']:g} | "
              f"{'' if o['price'] is None else o['price']} | {o['status']} | {o['kind']} |" for o in orders]
        if positions:
            L += ["", "## Open positions", ""] + [f"- {x.symbol}: {x.qty} at {x.avg_entry_price}" for x in positions]
        L += fill_quality(day)
    except Exception:
        L += ["**Audit could not run.**", "", "```", traceback.format_exc()[-1500:], "```"]
        problem = True
    report.write_text("\n".join(L) + "\n")
    print("\n".join(L[:8]))
    if a.strict and problem:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
