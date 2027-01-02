"""The swing elves: the published bounce rules that passed rule 12 on 1 January 2027, on paper.

    python swing_bot.py --bot bounce-spy        # run once a session, in the close job, before the close-out

One decision a day at 15:55 New York, with the price then standing for the day's close.
RSI bounce (bounce-spy, bounce-qqq; batch22.rsi_bounce):
  flat     buy when the 2-day RSI is below 15;
  holding  sell when the price is above yesterday's high.
Bar strength (bounce-ibs-qqq; batch22.ibs_bounce): where the price sits in today's range, 0 at the low and 1 at the high:
  flat     buy below 0.10;
  holding  sell above 0.50.
Nothing else: no stop, no time limit, settings as published and as tested.

This is the only kind of elf that holds shares overnight (rule 20, Mark's decision). Its state file
state/swing_<bot>.json is the record the close-out and the audit go by: shares it says are held stay open, and
anything else in the account is closed. Paper only, shares only, buying only, never more than its own pot.
"""
from __future__ import annotations

import argparse
import json
import os
from datetime import timedelta
from pathlib import Path

import numpy as np
import pandas as pd

import paper_bot as pb
from batch22 import rsi
from engine import Config

BELOW, PERIOD = 15, 2
IBS_BOTS = ("bounce-ibs-qqq",)
WEAK, STRONG = 0.10, 0.50
TOO_EARLY_MIN = 60        # sleeping longer than this would run the close job past its time limit, and the close-out with it
DECIDE_AT, TOO_LATE = "15:55", "15:59"
COST_BPS = 1.0
MIN_HISTORY = 30


def decide(closes, highs, last: float, holding: bool):
    """'buy', 'sell' or None. `closes` and `highs` are earlier sessions, oldest first, today not among them."""
    if holding:
        return "sell" if last > highs[-1] else None
    r = rsi(pd.Series(list(closes) + [last], dtype=float), PERIOD).iloc[-1]
    return "buy" if np.isfinite(r) and r < BELOW else None


def strength(last: float, high: float, low: float) -> float:
    """Where the price sits in the day's range. No range means the middle, which is no signal."""
    high, low = max(high, last), min(low, last)
    return (last - low) / (high - low) if high > low else 0.5


def decide_ibs(s: float, holding: bool):
    if holding:
        return "sell" if s > STRONG else None
    return "buy" if s < WEAK else None


def clearance(bot: str, today: str) -> str:
    """The master bot's decision for today: "yes", "no" (it ran today and did not clear this elf) or "unknown"
    (no decision on file for today, because the morning job failed or the file cannot be read)."""
    try:
        t = json.loads(Path("state/today.json").read_text())
        if str(t.get("checked", ""))[:10] != today:
            return "unknown"
        return "yes" if bot in t.get("allowed", []) else "no"
    except Exception:
        return "unknown"


def cleared(bot: str, today: str) -> bool:
    return clearance(bot, today) == "yes"


def run(broker, cfg: Config, bot: str) -> str:
    sym = pb.SWING[bot]
    now = broker.now()
    today = str(now.date())
    f = Path(f"state/swing_{bot}.json")
    st = dict(symbol=sym, shares=0, entry_px=0.0, entry_date="", entry_time="", decided="")
    if f.exists():
        st.update(json.loads(f.read_text()))       # an unreadable file stops the elf; the close-out then keeps nothing
    if st["decided"] == today:
        return f"{bot}: already decided today"
    session = broker.session()
    if session is None:
        return "market closed today"
    if session[1].hour < 16:
        return f"{bot}: early close day, no decision"
    if now >= pb.at(broker, TOO_LATE):
        return f"{bot}: too late to decide today, position unchanged"
    when = pb.at(broker, DECIDE_AT)
    if (when - now).total_seconds() > TOO_EARLY_MIN * 60:
        return f"{bot}: started at {now:%H:%M}, too early to wait for {DECIDE_AT}; no decision, position unchanged"
    if now < when:
        broker.sleep((when - now).total_seconds())
    # Mark's decision, 2 January 2027: sent home by the master (or the STOP file) means sell. No decision on file
    # for today is different: the morning job failed, nobody judged this elf, and selling would be a trade the
    # tested rule never makes. Then it holds, may still make the sale its own rule calls for, never buys, and
    # fails the step so the alert goes out.
    verdict = "no" if pb.STOP_FILE.exists() else clearance(bot, today)
    may_trade = verdict == "yes"
    last = broker.last_price(sym)
    note = ""

    def save():
        st["decided"] = today
        Path("state").mkdir(exist_ok=True)
        f.write_text(json.dumps(st))

    def order_row(qty, px, kind):
        t = broker.now()
        pb._append(pb.SWING_ORDERS, pb.SWING_FIELDS, dict(date=t.date(), time=f"{t:%H:%M:%S}", bot=bot, symbol=sym,
                                                          qty=qty, price=round(px, 4), kind=kind))

    def book_exit(px, reason, ordered=True, n=None):
        pot = pb.current_pot(cfg, bot)
        n = st["shares"] if n is None else n
        cost = COST_BPS / 1e4 * st["entry_px"] * n
        pnl = (px - st["entry_px"]) * n - cost
        t = broker.now()
        held = len(pd.bdate_range(st["entry_date"], today)) - 1 if st["entry_date"] else 0
        row = dict(bot=bot, date=t.date(), symbol=sym, side="long", strike=0, contracts=n, entry_time=st["entry_time"],
                   exit_time=f"{t:%H:%M:%S}", underlying_entry=round(st["entry_px"], 2), underlying_exit=round(px, 2),
                   option_entry=round(st["entry_px"], 2), option_exit=round(px, 2),
                   reason=f"{reason} (bought {st['entry_date']}, about {held} sessions)", costs_usd=round(cost, 2),
                   pnl_usd=round(pnl, 2), pot_usd=round(pot + pnl, 2))
        pb._append(pb.TRADES, pb.TRADE_FIELDS, row)
        pb.to_supabase("paper_trades", row)
        # A trade counts as completed only when the elf's own order closed all of it. Coil's release waits for one of these.
        whole = ordered and n >= st["shares"]
        day = dict(bot=bot, date=today, started=f"{t:%H:%M}", trades=int(whole), day_pnl_usd=round(pnl, 2),
                   pot_usd=round(pot + pnl, 2), notes=reason)
        pb._append(pb.DAILY, pb.DAILY_FIELDS, day)
        pb.to_supabase("paper_daily", day)
        if ordered:
            order_row(-n, px, "exit")
        print(f"{t:%H:%M} EXIT {bot} long {n} {sym} at {px:.2f} ({reason}) pnl USD {pnl:+.2f} | pot USD {pot + pnl:,.0f}", flush=True)
        if n >= st["shares"]:
            st.update(shares=0, entry_px=0.0, entry_date="", entry_time="")
        else:
            st["shares"] -= n
        return pnl

    def sell_all(reason):
        """Sell, and record only what really filled. Anything unsold stays on the record, so the close-out keeps it, and
        the failed step raises the alert."""
        want = st["shares"]
        px, n = broker.trade_shares_filled(sym, -want)
        n, pnl = abs(n), 0.0
        if n:
            pb.log_fill(bot, sym, -n, "exit", last, px, broker.now())
            pnl = book_exit(px, reason, n=n)
        save()
        if n < want:
            raise RuntimeError(f"{bot}: asked to sell {want} {sym}, {n} filled; {want - n} still held and recorded")
        return pnl

    # The account must hold at least what the record says. If the close-out or anything else sold it, say so.
    if st["shares"] and broker.held(sym) < st["shares"]:
        book_exit(last, "closed outside the elf, priced at the decision", ordered=False)
        save()
        return f"{bot}: record said shares were held but the account has fewer; recorded as closed, no new trade today"

    if st["shares"] and verdict == "no":
        sell_all("not cleared to trade, position closed")
        return f"{bot}: not cleared today, position closed"
    if not st["shares"] and not may_trade:
        return f"{bot}: not cleared to trade today"          # not marked decided: a later run may still act
    unjudged = verdict == "unknown"                          # only reached while holding

    def no_data(what):
        """No decision. With shares held that could be a missed sale, so the step fails and the alert goes out."""
        if st["shares"]:
            raise RuntimeError(f"{bot}: {what}, no decision; still holding {st['shares']} {sym}")
        return f"{bot}: {what}, no decision"

    if bot in IBS_BOTS:
        rng = broker.today_range(sym)
        if rng is None:
            return no_data("today's range is missing, short or behind")
        s = strength(last, *rng)
        action = decide_ibs(s, st["shares"] > 0)
        why_in, why_out = f"{s:.2f} of the day's range, below {WEAK:.2f}", "closed in the upper half of its day"
        waiting = f"at {s:.2f} of the day's range, needs more than {STRONG:.2f}"
    else:
        hist = broker.daily_history(sym)
        if len(hist) < MIN_HISTORY or (now.date() - hist.index[-1]) > timedelta(days=5):
            return no_data(f"daily history missing or stale ({len(hist)} days)")
        action = decide(hist["close"].values, hist["high"].values, last, st["shares"] > 0)
        why_in, why_out = f"RSI({PERIOD}) below {BELOW}", "closed above yesterday's high"
        waiting = f"not above yesterday's high of {hist['high'].values[-1]:.2f}"
    if unjudged and action != "sell":
        raise RuntimeError(f"{bot}: no decision from the master bot on file for today; still holding {st['shares']} {sym}, "
                           f"{waiting}. Held, not sold (Mark, 2 January 2027). Not marked decided: a later run may act")
    if action == "buy" and pb.halted(today):
        action, note = None, "signal to buy, but the desk is halted for new trades (rule 21)"
        save()
        pb.heartbeat(bot, f"{DECIDE_AT} check: {sym} {last:.2f}. {note[0].upper() + note[1:]}.", sym, last)
        return f"{bot}: {note}"
    if action == "buy":
        if broker.held(sym) < 0:                  # a day elf left a short behind: buying into it would hide both
            raise RuntimeError(f"{bot}: signal to buy, but the account is short {sym}; no order sent")
        n = int(pb.current_pot(cfg, bot) // last)
        if n < 1:
            note = "signal, but the pot buys no whole share"
        else:
            want = n
            px, n = broker.trade_shares_filled(sym, want)
            if n > 0:
                t = broker.now()
                pb.log_fill(bot, sym, n, "entry", last, px, t)
                st.update(shares=n, entry_px=px, entry_date=today, entry_time=f"{t:%H:%M:%S}")
                order_row(n, px, "entry")
                note = f"bought {n} {sym} at {px:.2f}, held overnight under rule 20"
                print(f"{t:%H:%M} ENTRY {bot} long {n} {sym} at {px:.2f} ({why_in})", flush=True)
            if n < want:                          # the record holds what filled, never what was asked for
                save()
                raise RuntimeError(f"{bot}: asked to buy {want} {sym}, {n} filled and recorded")
    elif action == "sell":
        pnl = sell_all(why_out)
        note = f"sold, pnl USD {pnl:+.2f}"
    else:
        note = f"holding {st['shares']} {sym}, {waiting}" if st["shares"] else "no signal"
    save()
    pb.heartbeat(bot, f"{DECIDE_AT} check: {sym} {last:.2f}. {note[0].upper() + note[1:]}.", sym, last)
    return f"{bot}: {note}"


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--bot", required=True, choices=sorted(pb.SWING))
    a = p.parse_args()
    if not os.environ.get("ALPACA_API_KEY") or not os.environ.get("ALPACA_SECRET_KEY"):
        raise SystemExit("Alpaca keys are not set.")
    print(run(pb.AlpacaBroker(), Config(), a.bot), flush=True)
