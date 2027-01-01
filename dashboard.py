"""Builds docs/data.json for the factory dashboard from the logs and state files.

    python dashboard.py
"""
import csv
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from engine import Config


def rows(path):
    p = Path(path)
    return list(csv.DictReader(p.open())) if p.exists() else []


def text(path):
    p = Path(path)
    return p.read_text() if p.exists() else ""


def jload(path, default):
    p = Path(path)
    try:
        return json.loads(p.read_text()) if p.exists() else default
    except Exception:
        return default


def held_overnight(folder="state"):
    """Shares the swing elves hold between sessions (rule 20), from their own records, in the page's open-trade format.
    The day elves' open_*.json files are cleared at the close, so without this the page showed nothing overnight."""
    out = []
    for p in sorted(Path(folder).glob("swing_*.json")):
        st = jload(p, {})
        if isinstance(st, dict) and st.get("shares"):
            since = str(st.get("entry_date", ""))
            out.append(dict(bot=p.stem[len("swing_"):], symbol=st.get("symbol", ""), side="long", label="long", strike=0,
                            contracts=st["shares"], entry_time=st.get("entry_time", ""), entry_date=since,
                            entry_px=round(float(st.get("entry_px", 0)), 2), option_entry=round(float(st.get("entry_px", 0)), 2)))
    return out


def main():
    cfg = Config()
    reg = jload("bots/registry.json", {"bots": [], "risk": {}})
    daily, trades = rows("logs/daily.csv"), rows("logs/paper_trades.csv")
    today = jload("state/today.json", {})
    decisions = {d["id"]: d for d in today.get("decisions", [])}

    bots = []
    for b in reg["bots"]:
        d = [r for r in daily if r.get("bot", "orb-0dte") == b["id"]]
        t = [r for r in trades if r.get("bot", "orb-0dte") == b["id"]]
        pots = [cfg.pot_usd] + [float(r["pot_usd"]) for r in d]
        wins = sum(1 for r in t if float(r["pnl_usd"]) > 0)
        bots.append(dict(id=b["id"], name=b["name"], status=b["status"], note=b.get("note", ""),
                         department=b.get("department", "lab"), elf=b.get("elf", b["id"]),
                         sessions=len(d), trades=len(t), wins=wins,
                         net_usd=round(pots[-1] - cfg.pot_usd, 2), pot_usd=round(pots[-1], 2),
                         drawdown=round(1 - pots[-1] / max(pots), 3),
                         decision=decisions.get(b["id"], {}).get("reason", ""),
                         allowed=decisions.get(b["id"], {}).get("allowed", False)))

    log = text("research/log.md")
    m = re.search(r"Attempts to date: (\d+)", log)
    log_rows = [[c.strip() for c in line.strip().strip("|").split("|")]
                for line in log.splitlines() if line.startswith("| ") and not line.startswith("| Date") and "---" not in line]
    queue = [re.sub(r"\*\*", "", re.match(r"\d+\.\s+(.*?)(\.|$)", l).group(1))[:90]
             for l in text("research/queue.md").splitlines() if re.match(r"\d+\.\s", l)]
    res = jload("results/research.json", {}).get("meta", {})
    health = [l[2:] for l in text("state/health.md").splitlines() if l.startswith("- ")]

    # Elf of the day: the trading bot that made the most on the latest session, if any made money.
    elf_names = {b["id"]: b.get("elf", b["id"]) for b in reg["bots"]}
    by_day = {}
    for r in trades:
        key = (r["date"], r.get("bot", "orb-0dte"))
        by_day[key] = by_day.get(key, 0.0) + float(r["pnl_usd"])
    stars, tally = [], {}
    for day in sorted({k[0] for k in by_day}):
        best = max(((v, k[1]) for k, v in by_day.items() if k[0] == day), default=None)
        if best and best[0] > 0:
            stars.append(dict(date=day, bot=best[1], elf=elf_names.get(best[1], best[1]), pnl=round(best[0], 2)))
            tally[elf_names.get(best[1], best[1])] = tally.get(elf_names.get(best[1], best[1]), 0) + 1
    last_day = max((k[0] for k in by_day), default=None)
    star = next((s for s in stars if s["date"] == last_day), None)
    # The award is only final once every bot cleared for that day has logged its session.
    cleared = today.get("allowed", []) if str(today.get("checked", ""))[:10] == str(last_day) else []
    logged = {r.get("bot", "orb-0dte") for r in daily if r["date"] == last_day}
    final = all(b in logged for b in cleared)
    beats = [jload(p, {}) for p in sorted(Path("state").glob("beat_*.json"))] if Path("state").exists() else []

    # The luck check (rule 17), for the "Road to real money" card.
    try:
        lk = json.loads(text("results/luck.json") or "{}")
        luck = dict(results=[dict(bot=x["bot"], passed=x["passed"], checks=6, ok=x["verdict"] == "Luck unlikely")
                             for x in lk.get("results", [])])
    except Exception:
        luck = dict(results=[])
    # Sprocket's close-out check: the audit's verdict and what share orders cost against what was expected.
    audit_text = text("state/audit.md")
    a_day, a_res = re.search(r"# Audit for (\S+)", audit_text), re.search(r"\*\*Result: (.*?)\*\*", audit_text)
    fills = rows("logs/fills.csv")
    f_day = max((r["date"] for r in fills), default="")
    per = {}
    for r in fills:
        if r["date"] == f_day:
            per.setdefault(r.get("bot", ""), []).append(float(r["slip_bps"]))
    every = [x for v in per.values() for x in v]
    audit = dict(date=a_day.group(1) if a_day else "", result=a_res.group(1) if a_res else "",
                 ok=bool(a_res) and "match" in a_res.group(1) and "to look at" not in a_res.group(1),
                 fills_date=f_day, fills=len(every), avg_bps=round(sum(every) / len(every), 2) if every else None,
                 by_elf=[dict(elf=elf_names.get(b, b), fills=len(v), avg_bps=round(sum(v) / len(v), 2), worst_bps=round(max(v), 2))
                         for b, v in sorted(per.items())])

    data = dict(
        updated=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        pot_start_usd=round(cfg.pot_usd, 2), pot_gbp=cfg.pot_gbp, risk=reg.get("risk", {}),
        bots=bots,
        departments=reg.get("departments", {}),
        elf_of_day=dict(date=last_day, star=star if final else None, final=final, tally=tally),
        audit=audit,
        luck=luck,
        heartbeats=[dict(b, elf=elf_names.get(b.get('bot'), b.get('bot'))) for b in beats if b],
        open_positions=([jload(p, {}) for p in sorted(Path("state").glob("open_*.json"))] if Path("state").exists() else []) + held_overnight(),
        daily=[dict(date=r["date"], bot=r.get("bot", ""), trades=int(r["trades"]), pnl=float(r["day_pnl_usd"]),
                    pot=float(r["pot_usd"]), notes=r.get("notes", "")) for r in daily][-90:],
        trades=[dict(date=r["date"], bot=r.get("bot", "orb-0dte"), elf=elf_names.get(r.get("bot", "orb-0dte"), ""),
                     symbol=r["symbol"], side=r["side"], strike=r["strike"],
                     entry=r["entry_time"], exit=r["exit_time"], reason=r["reason"], pnl=float(r["pnl_usd"]))
                for r in trades][-40:],
        research=dict(attempts=int(m.group(1)) if m else 0,
                      passed=sum(1 for v in jload("results/lockbox.json", {}).values() if v.get("passed")),
                      trials=sum(1 for b in reg["bots"] if b["status"] == "trial"),
                      candidates=len(jload("state/candidates.json", [])),
                      lockbox_days=res.get("lockbox_days_unread"), tested_to=res.get("validate_to"),
                      queue=queue,
                      log=[dict(date=r[0], idea=r[1], variants=r[2], result=r[4], decision=r[5])
                           for r in log_rows if len(r) >= 6][-8:]),
        health=health,
        go_live_sessions=60,
    )
    Path("docs").mkdir(exist_ok=True)
    Path("docs/data.json").write_text(json.dumps(data, indent=1))
    print(f"dashboard data written: {len(bots)} elves, {len(trades)} trades, {data['research']['attempts']} research attempts")


if __name__ == "__main__":
    main()
