"""Health bot: checks the machinery, not the strategy.

    python health.py         # writes state/health.md; exits 1 if something needs attention
"""
import csv
import os
import sys
from datetime import date, timedelta
from pathlib import Path

problems, notes = [], []
try:
    from alpaca.trading.client import TradingClient
    from alpaca.trading.requests import GetCalendarRequest
    tc = TradingClient(os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"], paper=True)
    acct = tc.get_account()
    notes.append(f"Alpaca paper account reachable, status {getattr(acct.status, 'value', acct.status)}.")
    clock = tc.get_clock()
    held = [p.symbol for p in tc.get_all_positions()]
    if held and not clock.is_open:
        problems.append(f"Positions open while the market is closed: {', '.join(held)}")
    else:
        notes.append(f"Open positions: {len(held)}.")
    cal = tc.get_calendar(GetCalendarRequest(start=date.today() - timedelta(days=10), end=date.today() - timedelta(days=1)))
    sessions = [str(c.date) for c in cal]
    logged = {r["date"] for r in csv.DictReader(open("logs/daily.csv"))} if Path("logs/daily.csv").exists() else set()
    active = Path("state/today.json").exists() and '"allowed": []' not in Path("state/today.json").read_text().replace("\n", "")
    missed = [s for s in sessions[-3:] if s not in logged]
    if active and logged and missed:
        problems.append(f"No session logged on trading days: {', '.join(missed)}")
    else:
        notes.append(f"Sessions logged in total: {len(logged)}.")
except Exception as e:  # report, never crash the workflow silently
    problems.append(f"Health check could not complete: {type(e).__name__}: {str(e)[:150]}")

out = ["# Health bot\n"] + [f"- PROBLEM: {p}" for p in problems] + [f"- {n}" for n in notes]
Path("state").mkdir(exist_ok=True)
Path("state/health.md").write_text("\n".join(out) + "\n")
print("\n".join(out))
sys.exit(1 if problems else 0)
