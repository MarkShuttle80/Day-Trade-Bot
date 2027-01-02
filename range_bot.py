"""Opening range bot: trades SPY or QQQ shares on the Alpaca paper account.

PAPER ONLY. The rule passed develop, validate and the lock-box on both funds on 31 December 2026
(research/log.md, ninth batch; the tested code is batch9.orb_vwap). Rules, frozen while it trades:
  * Opening range = high and low of 09:30 to 09:45 New York time.
  * Every 15 minutes from 10:00 to 15:00, look at the 15-minute candle that has just closed. Go long if it
    closed above the range AND above the session VWAP; short if below both. The candle's volume must be at
    least 25% above the average of the previous twenty 15-minute candles. First such signal only.
  * Stop at the middle of the opening range. Half the shares leave at 1.5 times the risk, half at 2.5 times.
  * No leverage: position size is the notional pot. Flat by 15:50. One trade a day.

Version 1.0 watches the price every 15 seconds and sends a market order when a level is crossed, so a fill
can be slightly past the level. The daily audit measures that gap.

    python range_bot.py --bot range-spy                 # whole session
    python range_bot.py --bot range-spy --until 15:10   # hand over, leaving the position open
    python range_bot.py --bot range-spy --resume        # pick up after a hand-over
"""
from __future__ import annotations

import argparse
import json
import os
from datetime import timedelta
from pathlib import Path

import pandas as pd

import paper_bot as pb
from engine import Config

VARIANTS = {
    "range-spy": dict(symbol="SPY"),
    "range-qqq": dict(symbol="QQQ"),
    # Trials, not passes (tenth batch, 31 December 2026). The rule unchanged on IWM, and the same rule counted
    # only once SPY has given its first signal of the day the same way (batch10.confirmed).
    "range-iwm": dict(symbol="IWM"),
    "range-iwm-spy": dict(symbol="IWM", leader="SPY"),
    # Version 1.1 on trial beside Bell and Dash (rule 18), from 4 January 2027. Same signals, same stop, same
    # targets. Only the orders differ: the entry is a limit order at the last price for up to 20 seconds, and a
    # target exit is a limit order at the target for up to 10 seconds. Whatever is unfilled goes at market, so the
    # same trades are always made. The question is whether fills come in cheaper.
    "range-spy-limit": dict(symbol="SPY", limit=True),
    "range-qqq-limit": dict(symbol="QQQ", limit=True),
}
ENTRY_WAIT, TARGET_WAIT = 20, 10
CHECKS = [f"{h:02d}:{m:02d}" for h in range(10, 15) for m in (0, 15, 30, 45)] + ["15:00"]
CLOSE_AT = "15:50"
VOLUME_MULT = 1.25
TARGETS = (1.5, 2.5)
POLL_SECONDS = 15
COST_BPS = 1.0   # round trip, the cost the rule was tested at


def signal(data: pd.DataFrame, when) -> tuple:
    """(side, stop, note) from 5-minute bars that completed before `when`. side is 1, -1 or 0.
    Mirrors batch9.orb_vwap for the candle that closed at `when`."""
    data = data[data.index < pd.Timestamp(when)]
    today = data[data.index.date == pd.Timestamp(when).date()]
    want = int((pd.Timestamp(when) - pd.Timestamp(when).replace(hour=9, minute=30)).total_seconds() // 300)
    if len(today) != want or today.empty or today.index[0].strftime("%H:%M") != "09:30":
        return 0, 0.0, f"{len(today)} of {want} bars"
    before = data.iloc[:len(data) - 3]                       # everything before this 15-minute candle
    if len(before) < 60:
        return 0, 0.0, "not enough history for the volume test"
    hi, lo = float(today["high"].iloc[:3].max()), float(today["low"].iloc[:3].min())
    close = float(today["close"].iloc[-1])
    typical = (today["high"] + today["low"] + today["close"]) / 3
    vol = today["volume"].cumsum()
    vwap = float(((typical * today["volume"]).cumsum() / vol.where(vol > 0, 1)).iloc[-1])
    side = 1 if close > hi and close > vwap else -1 if close < lo and close < vwap else 0
    if side == 0:
        return 0, 0.0, f"{close:.2f} inside {lo:.2f} to {hi:.2f} or the wrong side of VWAP {vwap:.2f}"
    usual = float(before["volume"].iloc[-60:].mean()) * 3
    now = float(today["volume"].iloc[-3:].sum())
    if now < VOLUME_MULT * usual:
        return 0, 0.0, f"break {'up' if side == 1 else 'down'} on thin volume ({now / max(usual, 1):.2f} of usual)"
    return side, (hi + lo) / 2, "signal"


def run(broker, cfg: Config, bot: str, until: str = None, resume: bool = False) -> str:
    sym = VARIANTS[bot]["symbol"]
    use_limits = bool(VARIANTS[bot].get("limit"))
    t = broker.now()
    today = str(t.date())
    state_file = Path(f"state/range_{bot}.json")
    if pb.ran_today(today, bot):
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

    st = dict(date=today, started=f"{t:%H:%M}", day_pnl=0.0, trades=0, notes=[], phase="watch", side=0, stop=0.0,
              entry_px=0.0, entry_time="", legs=[], done=[])
    if resume and state_file.exists():
        saved = json.loads(state_file.read_text())
        if saved.get("date") == today:
            st = saved
    pot = pb.current_pot(cfg, bot)
    print(f"{t:%H:%M} NY | {bot} | notional pot USD {pot:,.0f} | {st['phase']}", flush=True)

    def card():
        left = sum(leg["shares"] for leg in st["legs"] if leg["open"])
        return dict(symbol=sym, label="long" if st["side"] == 1 else "short", strike=0, contracts=left,
                    entry_time=st["entry_time"], entry_px=round(st["entry_px"], 2)) if left else None

    def close_legs(legs, reason, seen=None):
        """One market order for the given legs; one logged trade per leg. `seen` is the price that set it off."""
        nonlocal pot
        qty = sum(leg["shares"] for leg in legs)
        if use_limits and reason == "target":
            # Never worse than the furthest target among these legs unless ten seconds pass without a fill.
            goal = max(leg["target"] for leg in legs) if st["side"] == 1 else min(leg["target"] for leg in legs)
            px, at_limit = broker.trade_shares_limit(sym, -st["side"] * qty, goal, TARGET_WAIT)
            st["notes"].append(f"target: {at_limit} of {qty} at the limit")
        else:
            px = broker.trade_shares(sym, -st["side"] * qty)
        when = broker.now()
        for leg in legs:
            ref = st["stop"] if reason == "stop" else leg["target"] if reason == "target" else seen
            pb.log_fill(bot, sym, -st["side"] * leg["shares"], reason, ref, px, when)
            cost = COST_BPS / 1e4 * st["entry_px"] * leg["shares"]
            pnl = st["side"] * (px - st["entry_px"]) * leg["shares"] - cost
            pot += pnl
            st["day_pnl"] += pnl
            st["trades"] += 1
            leg["open"] = False
            row = dict(bot=bot, date=when.date(), symbol=sym, side="long" if st["side"] == 1 else "short", strike=0,
                       contracts=leg["shares"], entry_time=st["entry_time"], exit_time=f"{when:%H:%M:%S}",
                       underlying_entry=round(st["entry_px"], 2), underlying_exit=round(px, 2),
                       option_entry=round(st["entry_px"], 2), option_exit=round(px, 2), reason=reason,
                       costs_usd=round(cost, 2), pnl_usd=round(pnl, 2), pot_usd=round(pot, 2))
            pb._append(pb.TRADES, pb.TRADE_FIELDS, row)
            pb.to_supabase("paper_trades", row)
            print(f"{when:%H:%M} EXIT {bot} {row['side']} {leg['shares']} at {px:.2f} ({reason}) pnl USD {pnl:+.2f} "
                  f"| pot USD {pot:,.0f}", flush=True)
        if not any(leg["open"] for leg in st["legs"]):
            st["phase"] = "done"
        pb.publish(card(), bot)

    stop_at = pb.at(broker, until) if until else None
    close_at = pb.at(broker, CLOSE_AT)
    handed_over = False
    faults = 0

    while st["phase"] != "done":
        now = broker.now()
        if stop_at is not None and now >= stop_at:
            handed_over = True
            break
        if st["phase"] == "watch":
            pending = [c for c in CHECKS if c not in st["done"]]
            if not pending:
                st["phase"] = "done"
                break
            hhmm = pending[0]
            when = pb.at(broker, hhmm)
            if now > when + timedelta(minutes=5):
                st["done"].append(hhmm)            # started late: a candle already gone is not traded
                continue
            if stop_at is not None and when + timedelta(seconds=20) >= stop_at:
                handed_over = True
                break
            if now < when + timedelta(seconds=20):
                broker.sleep((when - now).total_seconds() + 20)
            st["done"].append(hhmm)
            try:
                side, stop, note = signal(broker.recent_bars(sym, 7), when)
            except Exception as e:                 # a data fault skips this candle, it does not stop the bot
                side, stop, note = 0, 0.0, f"bars unavailable ({type(e).__name__})"
                print(f"{hhmm} {bot} data fault: {e}", flush=True)
            leader = VARIANTS[bot].get("leader")
            if side != 0 and leader:
                # The leader's FIRST signal of the day sets the only direction this bot may trade.
                try:
                    lead_bars = broker.recent_bars(leader, 7)
                    first = next((x for x in (signal(lead_bars, pb.at(broker, c))[0] for c in CHECKS
                                              if pb.at(broker, c) <= when) if x), 0)
                except Exception as e:
                    first = None
                    print(f"{hhmm} {bot} leader data fault: {e}", flush=True)
                if first != side:
                    way = "up" if side == 1 else "down"
                    note = (f"break {way} but {leader} bars unavailable" if first is None else
                            f"break {way}, {leader} has not signalled yet" if first == 0 else
                            f"break {way}, but {leader} signalled the other way first")
                    side = 0
            if side == 0:
                if hhmm.endswith(("00", "30")):
                    pb.heartbeat(bot, f"{hhmm} check: {sym} {note}. No trade.")
                if "bars" in note or "history" in note:
                    st["notes"].append(f"{hhmm} {note}")
                continue
            if pb.halted(f"{broker.now():%Y-%m-%d}"):
                st["notes"].append(f"{hhmm} signal, but the desk is halted for new trades (rule 21)")
                st["phase"] = "done"
                break
            px = broker.last_price(sym)
            if side * (px - stop) <= 0:
                st["notes"].append(f"{hhmm} signal but price already through the stop")
                st["phase"] = "done"
                break
            shares = max(1, int(pot // px))
            if use_limits:
                fill, at_limit = broker.trade_shares_limit(sym, side * shares, px, ENTRY_WAIT)
                st["notes"].append(f"entry: {at_limit} of {shares} at the limit")
            else:
                fill = broker.trade_shares(sym, side * shares)
            pb.log_fill(bot, sym, side * shares, "entry", px, fill, broker.now())
            risk = side * (fill - stop)
            a = shares // 2
            st.update(phase="in", side=side, stop=stop, entry_px=fill, entry_time=f"{broker.now():%H:%M:%S}",
                      legs=[dict(shares=n, target=fill + side * r * risk, open=True)
                            for n, r in ((shares - a, TARGETS[0]), (a, TARGETS[1])) if n > 0])
            goals = ", ".join(format(leg["target"], ".2f") for leg in st["legs"])
            print(f"{broker.now():%H:%M} ENTRY {bot} {'long' if side == 1 else 'short'} {shares} {sym} at {fill:.2f} "
                  f"stop {stop:.2f} targets {goals}", flush=True)
            pb.publish(card(), bot)
            if risk <= 0:
                close_legs(st["legs"], "stop")
            continue
        # in a position: watch the price
        if now >= close_at:
            try:
                seen = broker.last_price(sym)
            except Exception:
                seen = None
            close_legs([leg for leg in st["legs"] if leg["open"]], "close", seen)
            break
        try:
            px = broker.last_price(sym)
            faults = 0
        except Exception as e:                     # a price fault must not strand an open position
            faults += 1
            print(f"{now:%H:%M:%S} {bot} price fault {faults}: {e}", flush=True)
            if faults >= 40:                       # ten minutes blind: leave now
                close_legs([leg for leg in st["legs"] if leg["open"]], "data fault")
                st["notes"].append("closed after ten minutes without a price")
                break
            broker.sleep(POLL_SECONDS)
            continue
        live = [leg for leg in st["legs"] if leg["open"]]
        if st["side"] * (px - st["stop"]) <= 0:
            close_legs(live, "stop")
            continue
        hit = [leg for leg in live if st["side"] * (px - leg["target"]) >= 0]
        if hit:
            close_legs(hit, "target")
            continue
        if now.minute % 15 == 0 and st.get("beat") != f"{now:%H:%M}":   # a quarter-hourly report while holding
            st["beat"] = f"{now:%H:%M}"
            left = sum(leg["shares"] for leg in live)
            pb.heartbeat(bot, f"{now:%H:%M} check: {sym} {px:.2f}. Holding {left}, stop {st['stop']:.2f}, "
                              f"next target {live[0]['target']:.2f}.", sym, px)
        nxt = min(POLL_SECONDS, max((close_at - now).total_seconds(), 1))
        if stop_at is not None:
            nxt = min(nxt, max((stop_at - now).total_seconds(), 1))
        broker.sleep(nxt)

    if handed_over:
        Path("state").mkdir(exist_ok=True)
        state_file.write_text(json.dumps(st))
        return f"{bot} handed over at {until} ({st['phase']})"
    if state_file.exists():
        state_file.unlink()
    row = dict(bot=bot, date=today, started=st["started"], trades=st["trades"], day_pnl_usd=round(st["day_pnl"], 2),
               pot_usd=round(pot, 2), notes="; ".join(st["notes"]))
    pb._append(pb.DAILY, pb.DAILY_FIELDS, row)
    pb.to_supabase("paper_daily", row)
    return f"{bot} done: {st['trades']} exits, day pnl USD {st['day_pnl']:+.2f}, pot USD {pot:,.0f}"


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--bot", required=True, choices=sorted(VARIANTS))
    p.add_argument("--until")
    p.add_argument("--resume", action="store_true")
    a = p.parse_args()
    if not os.environ.get("ALPACA_API_KEY") or not os.environ.get("ALPACA_SECRET_KEY"):
        raise SystemExit("Alpaca keys are not set.")
    print(run(pb.AlpacaBroker(), Config(), a.bot, a.until, a.resume), flush=True)
