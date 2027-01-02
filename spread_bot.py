"""Option-selling paper bots: same-day, defined-risk credit spreads.

PAPER ONLY, on the Alpaca paper endpoint. These are FORWARD TESTS: selling options cannot be
back-tested with modelled prices, because the model would decide the answer. Each version was
declared before any trade and counts as one research attempt.

Why it might work: option buyers pay for protection and for lottery tickets, and our own tests
show buyers of short-dated options lose steadily to time decay and costs. The seller collects
that, in exchange for occasional larger losses. The long leg caps every loss.

    python spread_bot.py --bot spread-put-spy
"""
from __future__ import annotations

import argparse
import os
import math

import paper_bot as pb
from engine import Config, find_signal

# The three versions under test. Do not edit while they trade (research/RULES.md rule 7).
VARIANTS = {
    # Sell a put spread on SPY every morning, about 0.5% below the market.
    "spread-put-spy": dict(symbol="SPY", kind="put", width=2.0, otm=0.005, entry="clock"),
    # Sell both sides on QQQ: profits if the market stays inside a band.
    "spread-condor-qqq": dict(symbol="QQQ", kind="condor", width=2.0, otm=0.005, entry="clock"),
    # Sell the spread behind an opening range breakout on IWM: profits unless the move fully reverses.
    "spread-trend-iwm": dict(symbol="IWM", kind="trend", width=1.0, otm=0.005, entry="breakout"),
}
# New York time, for the clock-based versions. They enter at 10:00 on a normal day. The window runs to 12:00
# (it was 10:30) so a late start still gets its one attempt; version 1.1, 31 December 2026.
ENTRY_FROM, ENTRY_TO = "10:00", os.environ.get("OPTIONS_ENTRY_TO", "12:00")
TAKE_PROFIT = 0.5     # close when half the credit has been earned
STOP_MULT = 2.0       # close when the spread costs twice the credit to buy back
MIN_CREDIT = 0.10     # below this, costs eat the trade
MAX_CONTRACTS = 2


def build_legs(sym: str, day, spot: float, sides, width: float, otm: float):
    legs, shorts = [], []
    for side in sides:
        if side == "put":
            short_k = math.floor(spot * (1 - otm))
            long_k = short_k - width
        else:
            short_k = math.ceil(spot * (1 + otm))
            long_k = short_k + width
        call = side == "call"
        legs.append(dict(symbol=pb.occ_symbol(sym, day, short_k, call), action="sell"))
        legs.append(dict(symbol=pb.occ_symbol(sym, day, long_k, call), action="buy"))
        shorts.append(short_k)
    return legs, shorts


def spread_quote(broker, legs):
    """(credit if sold at market, mid value, debit to buy back at market), or None without quotes."""
    sell_now = mid = buy_back = 0.0
    for leg in legs:
        bid, ask = broker.quote(leg["symbol"])
        if not (pb.ok(ask) and bid is not None and bid >= 0):
            return None
        sign = 1 if leg["action"] == "sell" else -1
        sell_now += bid if sign == 1 else -ask
        buy_back += ask if sign == 1 else -bid
        mid += sign * (bid + ask) / 2
    return sell_now, mid, buy_back


def costs(cfg: Config, legs, contracts: int) -> float:
    return 2 * len(legs) * pb.commission(cfg, contracts)  # open and close, every leg


def run(broker, cfg: Config, bot: str) -> str:
    v = VARIANTS[bot]
    sym, width = v["symbol"], v["width"]
    t = broker.now()
    today = str(t.date())
    if pb.ran_today(today, bot) and os.environ.get("OPTIONS_RERUN") != "1":
        return "already ran today"
    if pb.STOP_FILE.exists():
        return "STOP file present, not trading"
    if t < pb.at(broker, "09:00"):
        return "too early, a later scheduled run will trade"
    session = broker.session()
    if session is None:
        return "market closed today"
    if session[1].hour < 16:
        return "early close day, not trading"

    started, pot = f"{t:%H:%M}", pb.current_pot(cfg, bot)
    day_pnl, n_trades, notes, pos, done = 0.0, 0, [], None, False
    print(f"{t:%H:%M} NY | {bot} | notional pot USD {pot:,.0f}", flush=True)
    first = pb.at(broker, ENTRY_FROM if v["entry"] == "clock" else "09:45")
    wait = (first - broker.now()).total_seconds()
    if wait > 0:
        broker.sleep(wait + 5)
    last_entry = pb.at(broker, ENTRY_TO if v["entry"] == "clock" else cfg.last_entry)

    while True:
        t = broker.now()
        if pos is not None:
            q = spread_quote(broker, pos["legs"])
            # the buy-back price that earns half the credit, rounded down to a whole cent
            goal = math.floor(pos["entry_px"] * (1 - TAKE_PROFIT) * 100 + 1e-9) / 100
            reason = None
            if t >= pb.at(broker, cfg.flat_time):
                reason = "time"
            elif q and q[1] >= pos["entry_px"] * STOP_MULT:
                reason = "stop"
            elif q and q[2] <= goal:
                # One quote is not enough: the free options feed shows prices the market will not trade at
                # (30 and 31 December 2026). The target needs two checks in a row.
                pos["seen"] = pos.get("seen", 0) + 1
                if pos["seen"] >= 2:
                    reason = "target"
            else:
                pos["seen"] = 0
            if reason is None:
                broker.sleep(30)
                continue
            if reason == "target":
                # Bid the target price once. If the market will not sell there, the target was not really
                # reached: stay in and keep watching. Never pay up to leave at a "target".
                filled, debit = broker.close_spread(pos["legs"], pos["contracts"], goal, None)
                if filled < 1:
                    pos["seen"] = 0
                    if not pos.get("told"):
                        pos["told"] = True
                        notes.append("target quoted but not filled, still holding")
                        print(f"{t:%H:%M} {bot} target quoted at {q[2]:.2f} but no fill at {goal:.2f}, holding", flush=True)
                    broker.sleep(30)
                    continue
            else:
                limit = min(pos["max_debit"], (q[2] if q else pos["max_debit"]) + 0.02)
                filled, debit = broker.close_spread(pos["legs"], pos["contracts"], limit, pos["max_debit"])
            filled = min(filled, pos["contracts"])
            fees = costs(cfg, pos["legs"], filled)
            pnl = (pos["entry_px"] - debit) * 100 * filled - fees
            pot += pnl
            day_pnl += pnl
            n_trades += 1
            row = dict(bot=bot, date=t.date(), symbol=sym, side=pos["label"], strike=pos["strike"],
                       contracts=filled, entry_time=pos["entry_time"], exit_time=f"{t:%H:%M:%S}",
                       underlying_entry=round(pos["entry"], 2), underlying_exit=round(broker.last_price(sym), 2),
                       option_entry=pos["entry_px"], option_exit=round(debit, 2), reason=reason,
                       costs_usd=round(fees, 2), pnl_usd=round(pnl, 2), pot_usd=round(pot, 2))
            pb._append(pb.TRADES, pb.TRADE_FIELDS, row)
            pb.to_supabase("paper_trades", row)
            print(f"{t:%H:%M} EXIT {bot} {reason} x{filled} pnl USD {pnl:+.2f} | pot USD {pot:,.0f}", flush=True)
            left = pos["contracts"] - filled
            if left > 0:                      # part filled at the target: keep watching the rest
                pos["contracts"], pos["seen"] = left, 0
                pb.publish(pos, bot)
                continue
            pos = None
            pb.publish(None, bot)

        if done or t > last_entry:
            break

        sides, spot = None, None
        if v["entry"] == "clock":
            sides, spot = (["put", "call"] if v["kind"] == "condor" else ["put"]), broker.last_price(sym)
        else:
            df = pb.live_frame(broker, sym)
            sig = find_signal(df, cfg) if len(df) else None
            if sig is not None:
                if sig["entry_i"] != len(df) - 1:
                    notes.append("breakout missed")
                    done = True
                else:  # sell the spread behind the move: puts under an up-break, calls over a down-break
                    sides, spot = (["put"] if sig["direction"] == 1 else ["call"]), sig["entry"]
        if sides:
            done = True  # one attempt a day, taken or not
            legs, shorts = build_legs(sym, t.date(), spot, sides, width, v["otm"])
            if not all(broker.tradable(leg["symbol"]) for leg in legs):
                notes.append("no same-day contract")
                continue
            q = spread_quote(broker, legs)
            if q is None:
                notes.append("no quote")
                continue
            credit = max(q[0], q[1] - 0.02)
            if credit < MIN_CREDIT:
                notes.append(f"credit {credit:.2f} too small")
                continue
            max_loss = (width - credit) * 100 + costs(cfg, legs, 1)   # per contract, the most it can lose
            contracts = min(MAX_CONTRACTS, int(cfg.risk_per_trade_pct * pot // max_loss))
            if contracts < 1:
                notes.append(f"max loss USD {max_loss:.0f} over budget USD {cfg.risk_per_trade_pct * pot:.0f}")
                continue
            if pb.halted(f"{broker.now():%Y-%m-%d}"):
                notes.append("the desk is halted for new trades (rule 21)")
                continue
            filled, got = broker.open_spread(legs, contracts, credit)
            if filled < 1:
                notes.append("entry not filled")
                continue
            label = ("condor" if len(sides) == 2 else f"{sides[0]} spread")
            pos = dict(symbol=sym, legs=legs, label=label, strike=shorts[0], contracts=filled, entry=spot,
                       entry_px=round(got, 2), max_debit=width + 0.10, entry_time=f"{t:%H:%M:%S}")
            print(f"{t:%H:%M} ENTRY {bot} {label} short {shorts} x{filled} for credit {got:.2f} "
                  f"| max loss USD {max_loss * filled:.0f}", flush=True)
            pb.publish(pos, bot)
            continue
        broker.sleep(20)

    row = dict(bot=bot, date=today, started=started, trades=n_trades, day_pnl_usd=round(day_pnl, 2),
               pot_usd=round(pot, 2), notes="; ".join(notes))
    pb._append(pb.DAILY, pb.DAILY_FIELDS, row)
    pb.to_supabase("paper_daily", row)
    return f"{bot} done: {n_trades} trades, day pnl USD {day_pnl:+.2f}, pot USD {pot:,.0f}"


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--bot", required=True, choices=sorted(VARIANTS))
    a = p.parse_args()
    if not os.environ.get("ALPACA_API_KEY") or not os.environ.get("ALPACA_SECRET_KEY"):
        raise SystemExit("Alpaca keys are not set.")
    cfg = Config()
    if os.environ.get("OPTIONS_FLAT"):          # an extra run must be flat before the main session's own close-out
        cfg.flat_time = os.environ["OPTIONS_FLAT"]
    print(run(pb.AlpacaBroker(), cfg, a.bot), flush=True)
