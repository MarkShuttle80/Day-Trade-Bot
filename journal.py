"""Journal bot: scores every paper bot's trades. Based on the day trade desk's journal review.

    python journal.py        # writes state/journal.md
"""
import json
from pathlib import Path

import pandas as pd

TRADES, DAILY, OUT = Path("logs/paper_trades.csv"), Path("logs/daily.csv"), Path("state/journal.md")
LIVE_GATE_SESSIONS, MIN_TRADES = 60, 40


def table(df, cols):
    head = "| " + " | ".join(cols) + " |\n|" + "---|" * len(cols)
    return head + "\n" + "\n".join("| " + " | ".join(str(r[c]) for c in cols) + " |" for _, r in df.iterrows())


def main():
    lines = ["# Journal bot\n"]
    if not TRADES.exists() or not DAILY.exists():
        lines.append("No paper sessions logged yet.")
        OUT.parent.mkdir(exist_ok=True)
        OUT.write_text("\n".join(lines) + "\n")
        print(lines[-1])
        return
    t, d = pd.read_csv(TRADES), pd.read_csv(DAILY)
    for frame in (t, d):
        if "bot" not in frame:
            frame["bot"] = "orb-0dte"
    reg = {b["id"]: b for b in json.loads(Path("bots/registry.json").read_text())["bots"]}
    for bot, dd in d.groupby("bot"):
        tt = t[t.bot == bot]
        n, sessions = len(tt), len(dd)
        lines.append(f"## {bot} ({reg.get(bot, {}).get('status', 'unknown')})\n")
        if n == 0:
            lines.append(f"{sessions} sessions, no trades yet.\n")
            continue
        wins, losses = tt[tt.pnl_usd > 0], tt[tt.pnl_usd <= 0]
        exp = tt.pnl_usd.mean()
        avg_loss = abs(losses.pnl_usd.mean()) if len(losses) else float("nan")
        lines.append(f"- Sessions {sessions}, trades {n}, win rate {len(wins) / n:.0%}")
        lines.append(f"- Average win USD {wins.pnl_usd.mean() if len(wins) else 0:.2f}, average loss USD "
                     f"{losses.pnl_usd.mean() if len(losses) else 0:.2f}")
        lines.append(f"- Expectancy after costs USD {exp:+.2f} a trade"
                     + (f" ({exp / avg_loss:+.2f}R)" if avg_loss == avg_loss and avg_loss > 0 else ""))
        lines.append(f"- Net USD {tt.pnl_usd.sum():+.2f}, costs USD {tt.costs_usd.sum():.2f}")
        if n < MIN_TRADES:
            lines.append(f"- **Under {MIN_TRADES} trades: these figures are noise. No conclusions.**")
        gate = sessions >= LIVE_GATE_SESSIONS and tt.pnl_usd.sum() > 0 and n >= MIN_TRADES
        lines.append(f"- Go-live gate: {'PASSED on paper, needs Mark to decide' if gate else 'not met'} "
                     f"({sessions}/{LIVE_GATE_SESSIONS} sessions)\n")
        by = tt.groupby("symbol").pnl_usd.agg(trades="size", net="sum").round(2).reset_index()
        lines.append(table(by, ["symbol", "trades", "net"]) + "\n")
        by = tt.groupby("reason").pnl_usd.agg(trades="size", net="sum").round(2).reset_index()
        lines.append(table(by, ["reason", "trades", "net"]) + "\n")
        tt = tt.assign(half_hour=tt.entry_time.astype(str).str[:2] + ":" + tt.entry_time.astype(str).str[3:5].map(
            lambda m: "00" if m.isdigit() and int(m) < 30 else "30"))
        by = tt.groupby("half_hour").pnl_usd.agg(trades="size", net="sum").round(2).reset_index()
        lines.append(table(by, ["half_hour", "trades", "net"]) + "\n")
        notes = dd.notes.dropna().astype(str)
        faults = notes[notes.str.len() > 0]
        if len(faults):
            lines.append("Session notes: " + "; ".join(f"{a}: {b}" for a, b in zip(dd.loc[faults.index, "date"], faults)) + "\n")
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
