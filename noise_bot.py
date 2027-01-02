"""Noise band momentum bot: trades QQQ shares on the Alpaca paper account.

PAPER ONLY. This is the first strategy to pass all three tests (develop, validate and the
lock-box) at a round-trip cost of about 1 basis point, which commission-free ETF shares or
index futures can deliver. It follows the published "noise area" intraday momentum idea:
only trade when price leaves the band that covers its normal move for that time of day.

Rules, frozen while it trades (research/RULES.md rule 7):
  * Every half hour from 10:00 to 15:30 New York time, look at the last completed 5-minute bar.
  * Band = today's open (or yesterday's close, whichever is further out) plus or minus the
    average move by that time of day over the last 14 sessions.
  * Flat: go long above the upper band, short below the lower band.
  * Long: leave when price closes below the higher of the upper band and VWAP. Short: the mirror.
  * No leverage: position size is the notional pot. Flat by 15:50.

    python noise_bot.py --bot noise-qqq                 # whole session
    python noise_bot.py --bot noise-qqq --until 15:10   # hand over, leaving the position open
    python noise_bot.py --bot noise-qqq --resume        # pick up after a hand-over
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
    "noise-qqq": dict(symbol="QQQ", kind="noise", lookback=14),
    # Trial, not a pass: positive in all three periods including the lock-box, but the combined
    # t-statistic is 2.63 against the 3 that rule 12 requires. Tested at a 2 bp cost.
    "noise-tsla": dict(symbol="TSLA", kind="noise", lookback=14, cost_bps=2.0),
    # Trial, not a pass: late-day momentum missed the bar (t 2.43 against 2.5). If QQQ is more than 1%
    # up or down on the day by 15:00, follow it to the close. One decision a day.
    "late-qqq": dict(symbol="QQQ", kind="late", threshold=0.01),
    # Trial, not a pass: Nimble's rules unchanged on the semiconductor ETF. Positive in develop (t 2.07)
    # and validate, short of the 2.5 that rule 12 requires. Its lock-box is unread and stays shut.
    "noise-smh": dict(symbol="SMH", kind="noise", lookback=14),
}
LATE_DECISION = "15:00"
DECISIONS = [f"{h:02d}:{m:02d}" for h in range(10, 16) for m in (0, 30)]   # 10:00 ... 15:30
CLOSE_AT = "15:50"
COST_BPS = 1.0   # round trip, the cost the strategy was tested at


def decide(pos: int, close: float, upper: float, lower: float, vwap: float) -> int:
    """The whole strategy: the new position (-1, 0 or 1) given the current one."""
    new = pos
    if pos == 1 and close < max(upper, vwap):
        new = 0
    if pos == -1 and close > min(lower, vwap):
        new = 0
    if new == 0:
        new = 1 if close > upper else -1 if close < lower else 0
    return new


def bands(history: pd.DataFrame, today: pd.DataFrame, lookback: int):
    """(upper, lower, vwap, close) for the last completed bar of today, or None if it cannot be worked out."""
    if today.empty:
        return None
    days = [g for _, g in history.groupby(history.index.date) if len(g) == 78 and g.index[0].date() < today.index[0].date()]
    if len(days) < lookback:
        return None
    bar_time = today.index[-1].time()
    moves = []
    for g in days[-lookback:]:
        at = g[g.index.time == bar_time]
        if at.empty:
            return None
        moves.append(abs(float(at["close"].iloc[0]) / float(g["open"].iloc[0]) - 1))
    sigma = sum(moves) / len(moves)
    day_open, prev_close = float(today["open"].iloc[0]), float(days[-1]["close"].iloc[-1])
    typical = (today["high"] + today["low"] + today["close"]) / 3
    vol = today["volume"].cumsum()
    vwap = float(((typical * today["volume"]).cumsum() / vol.where(vol > 0, 1)).iloc[-1])
    return (max(day_open, prev_close) * (1 + sigma), min(day_open, prev_close) * (1 - sigma),
            vwap, float(today["close"].iloc[-1]))


def run(broker, cfg: Config, bot: str, until: str = None, resume: bool = False) -> str:
    v = VARIANTS[bot]
    sym = v["symbol"]
    t = broker.now()
    today = str(t.date())
    state_file = Path(f"state/noise_{bot}.json")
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

    st = dict(date=today, started=f"{t:%H:%M}", day_pnl=0.0, trades=0, notes=[], pos=0, shares=0,
              entry_px=0.0, entry_time="", done=[])
    if resume and state_file.exists():
        saved = json.loads(state_file.read_text())
        if saved.get("date") == today:
            st = saved
    pot = pb.current_pot(cfg, bot)
    history = broker.history_bars(sym, 35)
    print(f"{t:%H:%M} NY | {bot} | notional pot USD {pot:,.0f} | position {st['pos']}", flush=True)

    def change(new: int, px_hint: float, when):
        """Move from the current position to the new one, logging each closed leg as a trade."""
        nonlocal pot
        if st["pos"] != 0:
            ref = px_hint
            if not ref or ref <= 0:                      # the 15:50 close has no bar price: take the last trade
                try:
                    ref = broker.last_price(sym)
                except Exception:
                    ref = 0.0
            px = broker.trade_shares(sym, -st["pos"] * st["shares"])
            pb.log_fill(bot, sym, -st["pos"] * st["shares"], "exit", ref, px, when)
            cost = v.get("cost_bps", COST_BPS) / 1e4 * st["entry_px"] * st["shares"]
            pnl = st["pos"] * (px - st["entry_px"]) * st["shares"] - cost
            pot += pnl
            st["day_pnl"] += pnl
            st["trades"] += 1
            row = dict(bot=bot, date=when.date(), symbol=sym, side="long" if st["pos"] == 1 else "short", strike=0,
                       contracts=st["shares"], entry_time=st["entry_time"], exit_time=f"{when:%H:%M:%S}",
                       underlying_entry=round(st["entry_px"], 2), underlying_exit=round(px, 2),
                       option_entry=round(st["entry_px"], 2), option_exit=round(px, 2),
                       reason="flip" if new != 0 else ("close" if f"{when:%H:%M}" >= CLOSE_AT else "band"),
                       costs_usd=round(cost, 2), pnl_usd=round(pnl, 2), pot_usd=round(pot, 2))
            pb._append(pb.TRADES, pb.TRADE_FIELDS, row)
            pb.to_supabase("paper_trades", row)
            print(f"{when:%H:%M} EXIT {bot} {row['side']} pnl USD {pnl:+.2f} | pot USD {pot:,.0f}", flush=True)
            st.update(pos=0, shares=0)
            pb.publish(None, bot)
        if new != 0 and pb.halted(f"{when:%Y-%m-%d}"):
            if not st.get("halt_said"):
                print(f"{when:%H:%M} NY | {bot}: signal, but the desk is halted for new trades (rule 21)", flush=True)
                st["halt_said"] = True
            new = 0
        if new != 0:
            shares = max(1, int(pot // px_hint))
            px = broker.trade_shares(sym, new * shares)
            pb.log_fill(bot, sym, new * shares, "entry", px_hint, px, when)
            st.update(pos=new, shares=shares, entry_px=px, entry_time=f"{when:%H:%M:%S}")
            print(f"{when:%H:%M} ENTRY {bot} {'long' if new == 1 else 'short'} {shares} {sym} at {px:.2f}", flush=True)
            pb.publish(dict(symbol=sym, label="long" if new == 1 else "short", strike=0, contracts=shares,
                            entry_time=st["entry_time"], entry_px=round(px, 2)), bot)

    stop_at = pb.at(broker, until) if until else None
    handed_over = False
    times = DECISIONS if v["kind"] == "noise" else [LATE_DECISION]
    for hhmm in times + [CLOSE_AT]:
        when = pb.at(broker, hhmm)
        if hhmm in st["done"]:
            continue
        if stop_at is not None and when >= stop_at:
            handed_over = True
            break
        now = broker.now()
        if hhmm != CLOSE_AT and now > when + timedelta(minutes=5):   # the close itself is never skipped
            # Started late: a decision more than five minutes old is not traded. On 31 December a 10:30
            # decision acted on at 10:40 filled 43 basis points away from the price it was made at.
            st["done"].append(hhmm)
            continue
        if now < when:
            broker.sleep((when - now).total_seconds() + 20)
        st["done"].append(hhmm)
        if hhmm == CLOSE_AT:
            change(0, 0.0, broker.now())
            break
        bars = broker.completed_bars(sym)
        bars = bars[bars.index < pd.Timestamp(when)]
        if v["kind"] == "late":
            prior = [g for _, g in history.groupby(history.index.date) if len(g) == 78 and g.index[0].date() < t.date()]
            if not prior or bars.empty:
                st["notes"].append("no prior close")
                continue
            close = float(bars["close"].iloc[-1])
            move = close / float(prior[-1]["close"].iloc[-1]) - 1
            if abs(move) > v["threshold"]:
                change(1 if move > 0 else -1, close, broker.now())
            else:
                st["notes"].append(f"day move {move:+.2%}, no trade")
                pb.heartbeat(bot, f"{sym} is {move:+.2%} on the day, inside 1%. No trade.")
            continue
        lv = bands(history, bars, v["lookback"])
        if lv is None:
            st["notes"].append(f"{hhmm} no band")
            continue
        upper, lower, vwap, close = lv
        new = decide(st["pos"], close, upper, lower, vwap)
        if new != st["pos"]:
            change(new, close, broker.now())
        else:
            where = "above its band" if close > upper else "below its band" if close < lower else "inside its band"
            pb.heartbeat(bot, f"{hhmm} check: {sym} {close:.2f} is {where} ({lower:.2f} to {upper:.2f}). "
                              + ("Holding." if st["pos"] else "No trade."), sym, close)

    if handed_over:
        Path("state").mkdir(exist_ok=True)
        state_file.write_text(json.dumps(st))
        return f"{bot} handed over at {until} with position {st['pos']}"
    if state_file.exists():
        state_file.unlink()
    row = dict(bot=bot, date=today, started=st["started"], trades=st["trades"], day_pnl_usd=round(st["day_pnl"], 2),
               pot_usd=round(pot, 2), notes="; ".join(st["notes"]))
    pb._append(pb.DAILY, pb.DAILY_FIELDS, row)
    pb.to_supabase("paper_daily", row)
    return f"{bot} done: {st['trades']} trades, day pnl USD {st['day_pnl']:+.2f}, pot USD {pot:,.0f}"


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--bot", required=True, choices=sorted(VARIANTS))
    p.add_argument("--until")
    p.add_argument("--resume", action="store_true")
    a = p.parse_args()
    if not os.environ.get("ALPACA_API_KEY") or not os.environ.get("ALPACA_SECRET_KEY"):
        raise SystemExit("Alpaca keys are not set.")
    print(run(pb.AlpacaBroker(), Config(), a.bot, a.until, a.resume), flush=True)
