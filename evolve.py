"""Evolution bot: applies the promotion and retirement rules without anyone's input.

    python evolve.py         # reads results/research.json and the logs, writes state/evolution.md

It can retire a failing paper bot and flag a research candidate. It cannot loosen a risk
limit, un-pause a bot or send anything live. Rules: research/RULES.md.
"""
import csv
import json
from datetime import date
from pathlib import Path

from engine import Config

REG, RES, OUT = Path("bots/registry.json"), Path("results/research.json"), Path("state/evolution.md")
T_MIN, N_MIN, RETIRE_SESSIONS = 2.5, 100, 60   # t raised from 2.0 after 100 attempts (rule 12)
EARLY_SESSIONS, EARLY_LOSS, EARLY_FILL = 20, 0.10, 0.30   # early read: drop clear losers and bots that rarely trade

START_POT = Config().pot_usd


def main():
    reg = json.loads(REG.read_text())
    lines, changed = ["# Evolution bot\n"], False

    # 1. Research candidates: positive after costs in both periods, t above 2 in develop.
    cands = []
    if RES.exists():
        res = json.loads(RES.read_text())
        for r in res["underlying"]:
            d, v = r["dev"], r["val"]
            if d["t"] > T_MIN and d["n"] >= N_MIN and v["mean_bps"] > 0 and v["n"] >= 30:
                cands.append(r)
        m = res["meta"]
        lines.append(f"Research: {m['variants_tested']} variants this run, tested to {m['validate_to']}, "
                     f"lock-box of {m['lockbox_days_unread']} days unread.\n")
    if cands:
        lines.append("**Candidates that passed develop and validate** (next step: lock-box check and build):\n")
        for r in cands:
            lines.append(f"- {r['strategy']} {r['symbol']} ({r['params']}): develop {r['dev']['mean_bps']} bps "
                         f"t {r['dev']['t']}, validate {r['val']['mean_bps']} bps")
    else:
        lines.append("No strategy passed develop and validate. Nothing is promoted.")
    Path("state").mkdir(exist_ok=True)
    Path("state/candidates.json").write_text(json.dumps(cands, indent=1))

    # 2. Retirement: a paper bot with 60 or more sessions and a net loss is closed.
    rows = list(csv.DictReader(open("logs/daily.csv"))) if Path("logs/daily.csv").exists() else []
    for b in reg["bots"]:
        mine = [r for r in rows if r.get("bot", "orb-0dte") == b["id"]]
        net = sum(float(r["day_pnl_usd"]) for r in mine)
        traded = sum(1 for r in mine if int(r["trades"]) > 0)
        if b["status"] in ("paper", "trial") and len(mine) >= EARLY_SESSIONS and net <= -EARLY_LOSS * START_POT:
            b["status"], b["retired_reason"] = "retired", (f"early read: {len(mine)} sessions, net USD {net:+.2f}, "
                                                         f"worse than -{EARLY_LOSS:.0%} of the pot ({date.today()})")
            changed = True
            lines.append(f"\n**Retired {b['id']}**: {b['retired_reason']}")
        elif b["status"] == "paper" and len(mine) >= EARLY_SESSIONS and traded < EARLY_FILL * len(mine):
            b["status"], b["retired_reason"] = "retired", (f"early read: traded on only {traded} of {len(mine)} sessions, "
                                                         f"so it cannot be judged ({date.today()})")
            changed = True
            lines.append(f"\n**Retired {b['id']}**: {b['retired_reason']}")
        elif b["status"] in ("paper", "trial") and len(mine) >= RETIRE_SESSIONS and net < 0:
            b["status"], b["retired_reason"] = "retired", f"{len(mine)} paper sessions, net USD {net:+.2f} ({date.today()})"
            changed = True
            lines.append(f"\n**Retired {b['id']}**: {b['retired_reason']}")
        elif b["status"] == "paused" and "plumbing test complete" in b.get("paused_reason", ""):
            b["status"], b["retired_reason"] = "retired", "connection test finished; strategy failed its back-test"
            changed = True
            lines.append(f"\n**Retired {b['id']}**: {b['retired_reason']}")
    if changed:
        REG.write_text(json.dumps(reg, indent=2) + "\n")

    lines.append("\n| Bot | Status | Sessions | Next checkpoint |\n|---|---|---|---|")
    for b in reg["bots"]:
        n = len([r for r in rows if r.get("bot", "orb-0dte") == b["id"]])
        nxt = "" if b["status"] != "paper" else (f"early read at {EARLY_SESSIONS}" if n < EARLY_SESSIONS else f"full gate at {RETIRE_SESSIONS}")
        lines.append(f"| {b['id']} | {b['status']} | {n} | {nxt} |")
    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
