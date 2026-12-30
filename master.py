"""Master bot: decides each day which trading bots may run, and stops any that break the rules.

    python master.py --pre     # before the session: who may trade today
    python master.py --post    # after the session: apply the rules, write state/status.md

Statuses in bots/registry.json:
  research       not trading; being tested by the research bot
  ready          built and tested, waiting for its release condition; the master bot moves it to paper
  plumbing_test  trades on paper for max_sessions only, to prove the connection
  paper          trades on paper; passed the backtest gate
  trial          trades on paper as a near miss; its paper sessions are its fresh test
  paused         stopped by the master bot or by hand
  retired        failed and closed
Nothing in this repo can trade real money. A status of "live" is refused.
"""
import argparse
import csv
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from engine import Config

REGISTRY = Path("bots/registry.json")
DAILY = Path("logs/daily.csv")
STATE = Path("state")
TRADING = ("plumbing_test", "paper", "trial")


def daily_rows(bot_id: str):
    if not DAILY.exists():
        return []
    return [r for r in csv.DictReader(DAILY.open()) if r.get("bot", bot_id) == bot_id]


def assess(bot: dict, risk: dict, start_pot: float) -> dict:
    rows = daily_rows(bot["id"])
    pots = [start_pot] + [float(r["pot_usd"]) for r in rows]
    peak = max(pots)
    drawdown = 1 - pots[-1] / peak if peak else 0.0
    streak = 0
    for r in reversed(rows):
        if float(r["day_pnl_usd"]) < 0:
            streak += 1
        else:
            break
    info = dict(id=bot["id"], status=bot["status"], sessions=len(rows),
                trades=sum(int(r["trades"]) for r in rows), pot_usd=round(pots[-1], 2),
                net_usd=round(pots[-1] - start_pot, 2), drawdown=round(drawdown, 3), losing_streak=streak)

    stop = None
    if bot["status"] == "live":
        stop = "live trading is not allowed from this repo"
    elif bot["status"] in TRADING:
        if Path("STOP").exists():
            stop = "STOP file present"
        elif drawdown >= risk["max_pot_drawdown"]:
            stop = f"pot down {drawdown:.0%} from its peak (limit {risk['max_pot_drawdown']:.0%})"
        elif streak >= risk["max_losing_days_in_row"]:
            stop = f"{streak} losing days in a row"
        elif bot["status"] == "plumbing_test" and len(rows) >= bot.get("max_sessions", 5):
            stop = f"plumbing test complete after {len(rows)} sessions"
    info["allowed"] = bot["status"] in TRADING and stop is None
    waiting = "built, waiting for the first bot to prove the order code" if bot["status"] == "ready" else f"status is {bot['status']}"
    info["reason"] = stop or ("cleared to trade on paper" if info["allowed"] else waiting)
    info["pause"] = stop is not None and bot["status"] in TRADING and stop != "STOP file present"
    return info


def main():
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--pre", action="store_true")
    g.add_argument("--post", action="store_true")
    a = p.parse_args()

    reg = json.loads(REGISTRY.read_text())
    start_pot = Config().pot_usd
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    changed = False
    # Release bots that were built and are waiting for another bot to prove the machinery.
    for b in reg["bots"]:
        rel = b.get("release_after")
        if b["status"] == "ready" and rel:
            ref = daily_rows(rel["bot"])
            if len(ref) >= rel["sessions"] and sum(int(r["trades"]) for r in ref) >= rel["trades"]:
                b["status"], b["released_at"] = "paper", now
                changed = True
    results = [assess(b, reg["risk"], start_pot) for b in reg["bots"]]
    STATE.mkdir(exist_ok=True)

    # The master bot pauses a bot itself when a rule trips. Only a person can un-pause it.
    for b, r in zip(reg["bots"], results):
        if r["pause"]:
            b["status"], b["paused_reason"], b["paused_at"] = "paused", r["reason"], now
            changed = True
    if changed:
        REGISTRY.write_text(json.dumps(reg, indent=2) + "\n")

    allowed = [r["id"] for r in results if r["allowed"]]
    if a.pre:
        (STATE / "today.json").write_text(json.dumps(dict(checked=now, allowed=allowed, decisions=results), indent=1))
        for r in results:
            print(f"{r['id']}: {'RUN' if r['allowed'] else 'HOLD'} ({r['reason']})")
        out = os.environ.get("GITHUB_OUTPUT")
        if out:
            with open(out, "a") as f:
                f.write(f"allowed={','.join(allowed)}\n")
    else:
        deps = reg.get("departments", {})
        lines = [f"# Master bot status\n\nUpdated {now}. Paper trading only.\n",
                 "| Department | Bots trading | Sessions | Trades | Net USD |", "|---|---|---|---|---|"]
        for key, dep in deps.items():
            mine = [r for b, r in zip(reg["bots"], results) if b.get("department") == key]
            if mine:
                lines.append(f"| {dep['name']} | {sum(1 for r in mine if r['allowed'])} of {len(mine)} | "
                             f"{max(r['sessions'] for r in mine)} | {sum(r['trades'] for r in mine)} | {sum(r['net_usd'] for r in mine):+.2f} |")
        lines += ["", "| Bot | Department | Status | Sessions | Trades | Net USD | Pot USD | Drawdown | Decision |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for b, r in zip(reg["bots"], results):
            lines.append(f"| {r['id']} | {deps.get(b.get('department'), {}).get('name', '')} | {b['status']} | {r['sessions']} | "
                         f"{r['trades']} | {r['net_usd']:+.2f} | {r['pot_usd']:,.2f} | {r['drawdown']:.0%} | {r['reason']} |")
        (STATE / "status.md").write_text("\n".join(lines) + "\n")
        print("\n".join(lines))


if __name__ == "__main__":
    main()
