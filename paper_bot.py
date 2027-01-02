"""Paper trading bot: SPY, QQQ and IWM same-day calls and puts on Alpaca.

PAPER ONLY. The Alpaca client is fixed to the paper endpoint, so live keys fail.
It trades the same rules as the backtest in engine.py, one position at a time,
against a notional pot that it tracks itself in logs/.

    python paper_bot.py             # run one trading session, then exit
    python paper_bot.py --flatten   # close every open option position and exit

Keys come from the environment: ALPACA_API_KEY and ALPACA_SECRET_KEY.
To pause the bot, add an empty file called STOP to the repo.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import re
import time
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

from engine import Config, find_signal

NY = ZoneInfo("America/New_York")
TRADES = Path("logs/paper_trades.csv")
DAILY = Path("logs/daily.csv")
STOP_FILE = Path("STOP")
# Rule 21 (Mark, 2 January 2027): a desk-wide halt on NEW trades for the rest of the day, written by the floor watch.
HALT_FILE = Path("state/halt_new.json")


def halted(today: str = None):
    """The reason no elf may open a NEW trade today, or None. Managing and closing trades already open is never
    blocked. The file carries its date, so a halt does not carry over to the next session. Unreadable means no halt."""
    try:
        h = json.loads(HALT_FILE.read_text())
        return (h.get("reason") or "halted") if h.get("date") == (today or f"{datetime.now(NY):%Y-%m-%d}") else None
    except Exception:
        return None


def halt_new(reason: str, today: str, when: str = ""):
    HALT_FILE.parent.mkdir(exist_ok=True)
    HALT_FILE.write_text(json.dumps(dict(date=today, time=when, reason=reason)))


# Rule 20 (Mark, 1 January 2027): the only elves that may hold shares overnight, and the fund each may hold.
SWING = {"bounce-spy": "SPY", "bounce-qqq": "QQQ", "bounce-ibs-qqq": "QQQ"}
SWING_ORDERS = Path("logs/swing_orders.csv")
SWING_FIELDS = ["date", "time", "bot", "symbol", "qty", "price", "kind"]


def swing_holdings(folder="state"):
    """{symbol: shares} that rule 20 lets stay open overnight, from the swing elves' own state files.
    Returns None if any file cannot be read or makes no sense. The caller must then close everything."""
    keep = {}
    for f in sorted(Path(folder).glob("swing_*.json")):
        try:
            st = json.loads(f.read_text())
            bot, shares = f.stem[len("swing_"):], st.get("shares", 0)
            if bot not in SWING or st.get("symbol") != SWING[bot] or isinstance(shares, bool) \
                    or not isinstance(shares, int) or shares < 0:
                return None
            if shares:
                keep[SWING[bot]] = keep.get(SWING[bot], 0) + shares
        except Exception:
            return None
    return keep
BOT_ID = os.environ.get("BOT_ID", "orb-0dte")
TRADE_FIELDS = ["bot", "date", "symbol", "side", "strike", "contracts", "entry_time", "exit_time",
                "underlying_entry", "underlying_exit", "option_entry", "option_exit",
                "reason", "costs_usd", "pnl_usd", "pot_usd"]
DAILY_FIELDS = ["bot", "date", "started", "trades", "day_pnl_usd", "pot_usd", "notes"]


def ok(x) -> bool:
    return x is not None and not math.isnan(float(x)) and float(x) > 0


def occ_symbol(sym: str, day, strike: float, call: bool) -> str:
    return f"{sym}{day:%y%m%d}{'C' if call else 'P'}{int(round(strike * 1000)):08d}"


def parse_occ(symbol: str):
    m = re.fullmatch(r"([A-Z]+)(\d{6})([CP])(\d{8})", symbol)
    return (m.group(1), m.group(3) == "C", int(m.group(4)) / 1000) if m else None


# ------------------------------------------------------------ broker

class OrderUnknown(RuntimeError):
    """The broker took an order but will not say what became of it. It must never be sent a second time."""


class AlpacaBroker:
    """Thin wrapper so the trading logic can be tested against a fake broker."""

    def __init__(self):
        from alpaca.data.historical import OptionHistoricalDataClient, StockHistoricalDataClient
        from alpaca.trading.client import TradingClient
        key, secret = os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"]
        self.trading = TradingClient(key, secret, paper=True)  # paper endpoint only
        self.stocks = StockHistoricalDataClient(key, secret)
        self.options = OptionHistoricalDataClient(key, secret)

    def now(self) -> datetime:
        return datetime.now(NY)

    def sleep(self, seconds: float):
        time.sleep(seconds)

    def session(self):
        """(open, close) in New York time if the market trades today, else None."""
        clock = self.trading.get_clock()
        today = self.now().date()
        if clock.is_open:
            return None, clock.next_close.astimezone(NY)
        if clock.next_open.astimezone(NY).date() == today:
            return clock.next_open.astimezone(NY), clock.next_close.astimezone(NY)
        return None

    def completed_bars(self, sym: str) -> pd.DataFrame:
        from alpaca.data.enums import DataFeed
        from alpaca.data.requests import StockBarsRequest
        from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
        t = self.now()
        start = t.replace(hour=9, minute=30, second=0, microsecond=0)
        req = StockBarsRequest(symbol_or_symbols=sym, timeframe=TimeFrame(5, TimeFrameUnit.Minute),
                               start=start, feed=DataFeed.IEX)
        df = self.stocks.get_stock_bars(req).df
        if df.empty:
            return df
        df = df.droplevel(0)[["open", "high", "low", "close", "volume"]].astype(float)
        df.index = df.index.tz_convert("America/New_York")
        return df[df.index + pd.Timedelta(minutes=5) <= pd.Timestamp(t)]

    def recent_bars(self, sym: str, days: int) -> pd.DataFrame:
        """Completed 5-minute bars for the last few sessions AND today, all from the same live feed, so a
        volume today can be compared with volumes on earlier days like for like."""
        from alpaca.data.enums import DataFeed
        from alpaca.data.requests import StockBarsRequest
        from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
        t = self.now()
        req = StockBarsRequest(symbol_or_symbols=sym, timeframe=TimeFrame(5, TimeFrameUnit.Minute),
                               start=t - timedelta(days=days), feed=DataFeed.IEX)
        df = self.stocks.get_stock_bars(req).df
        if df.empty:
            return df
        df = df.droplevel(0)[["open", "high", "low", "close", "volume"]].astype(float)
        df.index = df.index.tz_convert("America/New_York")
        df = df.between_time("09:30", "15:55")
        return df[df.index + pd.Timedelta(minutes=5) <= pd.Timestamp(t)]

    def last_price(self, sym: str) -> float:
        from alpaca.data.enums import DataFeed
        from alpaca.data.requests import StockLatestTradeRequest
        req = StockLatestTradeRequest(symbol_or_symbols=sym, feed=DataFeed.IEX)
        return float(self.stocks.get_stock_latest_trade(req)[sym].price)

    def tradable(self, option_symbol: str) -> bool:
        try:
            return bool(self.trading.get_option_contract(option_symbol).tradable)
        except Exception:
            return False

    def quote(self, option_symbol: str):
        from alpaca.data.enums import OptionsFeed
        from alpaca.data.requests import OptionLatestQuoteRequest
        req = OptionLatestQuoteRequest(symbol_or_symbols=option_symbol, feed=OptionsFeed.INDICATIVE)
        q = self.options.get_option_latest_quote(req)[option_symbol]
        return float(q.bid_price or 0), float(q.ask_price or 0)

    def _wait(self, order_id, seconds: int):
        from alpaca.trading.enums import OrderStatus
        final = (OrderStatus.FILLED, OrderStatus.CANCELED, OrderStatus.EXPIRED, OrderStatus.REJECTED)
        order, fault = None, None
        for k in range(seconds + 1):
            try:                                   # one failed status check must not look like a refused order
                order = self.trading.get_order_by_id(order_id)
            except Exception as e:
                fault = e
            if order is not None and order.status in final:
                break
            if k < seconds:
                time.sleep(1)
        if order is None:
            raise OrderUnknown(f"order {order_id} was sent but its status cannot be read: {str(fault)[:100]}")
        return order

    def _limit(self, option_symbol, qty, side, limit, wait):
        from alpaca.trading.enums import OrderStatus, TimeInForce
        from alpaca.trading.requests import LimitOrderRequest
        order = self.trading.submit_order(LimitOrderRequest(
            symbol=option_symbol, qty=qty, side=side, time_in_force=TimeInForce.DAY,
            limit_price=round(limit, 2)))
        order = self._wait(order.id, wait)
        if order.status != OrderStatus.FILLED:
            try:
                self.trading.cancel_order_by_id(order.id)
            except Exception:
                pass
            order = self._wait(order.id, 5)
        return int(float(order.filled_qty or 0)), float(order.filled_avg_price or 0)

    def buy(self, option_symbol: str, qty: int, limit: float):
        from alpaca.trading.enums import OrderSide
        return self._limit(option_symbol, qty, OrderSide.BUY, limit, 30)

    def sell(self, option_symbol: str, qty: int, limit: float):
        """Limit first. Anything left goes to market, because an exit must complete."""
        from alpaca.trading.enums import OrderSide, TimeInForce
        from alpaca.trading.requests import MarketOrderRequest
        filled, px = self._limit(option_symbol, qty, OrderSide.SELL, max(limit, 0.01), 20)
        left = qty - filled
        if left > 0:
            order = self.trading.submit_order(MarketOrderRequest(
                symbol=option_symbol, qty=left, side=OrderSide.SELL, time_in_force=TimeInForce.DAY))
            order = self._wait(order.id, 60)
            got, mpx = int(float(order.filled_qty or 0)), float(order.filled_avg_price or 0)
            px = (px * filled + mpx * got) / max(filled + got, 1)
            filled += got
        return filled, px

    def _mleg(self, legs, qty: int, limit_price: float, opening: bool, wait: int):
        """One multi-leg order. Alpaca's convention: a negative limit is a credit, a positive one a debit."""
        from alpaca.trading.enums import OrderClass, OrderSide, OrderStatus, PositionIntent, TimeInForce
        from alpaca.trading.requests import LimitOrderRequest, OptionLegRequest
        reqs = []
        for leg in legs:
            sell = (leg["action"] == "sell") == opening  # closing reverses every leg
            intent = (PositionIntent.SELL_TO_OPEN if sell else PositionIntent.BUY_TO_OPEN) if opening else \
                     (PositionIntent.SELL_TO_CLOSE if sell else PositionIntent.BUY_TO_CLOSE)
            reqs.append(OptionLegRequest(symbol=leg["symbol"], ratio_qty=1,
                                         side=OrderSide.SELL if sell else OrderSide.BUY, position_intent=intent))
        order = self.trading.submit_order(LimitOrderRequest(
            qty=qty, order_class=OrderClass.MLEG, time_in_force=TimeInForce.DAY,
            limit_price=round(limit_price, 2), legs=reqs))
        order = self._wait(order.id, wait)
        if order.status != OrderStatus.FILLED:
            try:
                self.trading.cancel_order_by_id(order.id)
            except Exception:
                pass
            order = self._wait(order.id, 5)
        return int(float(order.filled_qty or 0)), abs(float(order.filled_avg_price or 0))

    def open_spread(self, legs, qty: int, credit: float):
        return self._mleg(legs, qty, -abs(credit), True, 45)

    def close_spread(self, legs, qty: int, debit: float, max_debit: float):
        """Close as one package. If that fails, pay up; if that fails, close each leg of THIS spread on its own.
        It used to close everything in the account, which would also have closed other elves' shares."""
        if max_debit is None:      # a target exit: one bid at the target price, and no paying up if it is refused
            try:
                return self._mleg(legs, qty, abs(debit), False, 30)
            except Exception as e:
                print(f"target close attempt failed: {str(e)[:120]}", flush=True)
                return 0, 0.0
        for limit in (debit, max_debit):
            try:
                filled, px = self._mleg(legs, qty, abs(limit), False, 30)
                if filled >= qty:
                    return filled, px
            except Exception as e:
                print(f"spread close attempt failed: {str(e)[:120]}", flush=True)
        for leg in sorted(legs, key=lambda x: x["action"] != "sell"):   # buy back the short legs first
            try:
                self.trading.close_position(leg["symbol"])
            except Exception as e:
                print(f"could not close {leg['symbol']}: {str(e)[:120]}", flush=True)
        return qty, max_debit  # assume the worst price so results are never flattered

    def close_all(self):
        self.trading.close_all_positions(cancel_orders=True)

    def close_all_except(self, keep: dict) -> dict:
        """Rule 20: cancel every working order, close every option and every share position EXCEPT `keep`
        ({symbol: shares held long overnight}). Anything above the kept amount is sold; a short is always closed.
        Returns what was left open. One position the broker refuses does not stop the rest: every position is
        tried, and the refusals are raised together at the end so the step fails and the alert goes out."""
        self.trading.cancel_orders()
        left, refused = {}, []
        for pos in self.trading.get_all_positions():
            try:
                q = abs(float(pos.qty))
                held = -q if "short" in str(pos.side).lower() else q
                want = 0 if parse_occ(pos.symbol) else int(keep.get(pos.symbol, 0))
                if want <= 0 or held < 0:
                    self.trading.close_position(pos.symbol)
                    continue
                if held > want:
                    self._market(pos.symbol, -int(round(held - want)))
                left[pos.symbol] = min(held, want)
            except Exception as e:
                refused.append(f"{pos.symbol}: {str(e)[:120]}")
                print(f"FLATTEN: could not close {pos.symbol} ({str(e)[:120]}); carrying on with the rest", flush=True)
        if refused:
            raise RuntimeError("close-out incomplete, still open: " + "; ".join(refused))
        return left

    def held(self, sym: str) -> float:
        """Net shares held, for the elves that hold overnight. Zero only when the broker says there is no position. Any other
        fault is raised, because reading a failed call as "nothing held" would write off shares that are still there."""
        last = None
        for k in range(3):
            try:
                pos = self.trading.get_open_position(sym)
                q = abs(float(pos.qty))
                return -q if "short" in str(pos.side).lower() else q
            except Exception as e:
                if "position does not exist" in str(e).lower():
                    return 0.0
                last = e
                time.sleep(2)
        raise RuntimeError(f"cannot read the {sym} position: {str(last)[:120]}")

    def trade_shares_filled(self, sym: str, qty: int, wait: int = 60):
        """Market order that reports what really filled: (average price, signed shares). Anything unfilled is cancelled."""
        from uuid import uuid4
        from alpaca.trading.enums import OrderSide, TimeInForce
        from alpaca.trading.requests import MarketOrderRequest
        for k in range(3):
            tag = f"swing-{uuid4().hex}"           # our own name for the order, so we can ask whether it arrived
            try:
                order = self.trading.submit_order(MarketOrderRequest(
                    symbol=sym, qty=abs(int(qty)), side=OrderSide.BUY if qty > 0 else OrderSide.SELL,
                    time_in_force=TimeInForce.DAY, client_order_id=tag))
                break
            except Exception as e:
                print(f"order for {qty} {sym} not accepted cleanly: {str(e)[:120]}", flush=True)
                try:
                    order = self.trading.get_order_by_client_id(tag)
                    break                          # it did arrive: follow that one, never send another
                except Exception as look:
                    absent = getattr(look, "status_code", None) == 404
                try:
                    code = e.status_code
                except Exception:
                    code = None
                if code not in (403, 422) or not absent:   # only a plain refusal of an order that never arrived is safe to repeat
                    raise OrderUnknown(f"order for {qty} {sym} may or may not have been sent: {str(e)[:100]}")
                if k == 2:
                    return 0.0, 0
                time.sleep(5)
        number = order.id
        order = self._wait(number, wait)
        if int(float(order.filled_qty or 0)) < abs(int(qty)):
            try:
                self.trading.cancel_order_by_id(number)
            except Exception:
                pass
            order = self._wait(number, 5)
        n = int(float(order.filled_qty or 0))
        return float(order.filled_avg_price or 0), n if qty > 0 else -n

    def today_range(self, sym: str):
        """(high, low) of today's session so far, or None. Full-market bars up to 16 minutes ago, the live feed since."""
        day = self.now().date()
        full = self.history_bars(sym, 1)
        full = full[[x.date() == day for x in full.index]]
        live = self.completed_bars(sym)
        late = lambda x, minutes: len(x) and x.index[-1] >= pd.Timestamp(self.now()) - pd.Timedelta(minutes=minutes)
        # About 74 full-market bars are due at 15:55. Too few, or either feed running behind, and a late low could be missed.
        if len(full) < 60 or not late(full, 30) or not late(live, 15):
            return None
        both = [full, live]
        return max(float(x["high"].max()) for x in both), min(float(x["low"].min()) for x in both)

    def daily_history(self, sym: str, days: int = 120) -> pd.DataFrame:
        """Completed daily bars before today (close and high, adjusted for dividends and splits), oldest first."""
        from alpaca.data.enums import Adjustment, DataFeed
        from alpaca.data.requests import StockBarsRequest
        from alpaca.data.timeframe import TimeFrame
        t = self.now()
        df = None
        for feed in (DataFeed.SIP, DataFeed.IEX):
            try:
                df = self.stocks.get_stock_bars(StockBarsRequest(
                    symbol_or_symbols=sym, timeframe=TimeFrame.Day, start=t - timedelta(days=days),
                    end=t - timedelta(minutes=16), feed=feed, adjustment=Adjustment.ALL)).df
                if df is not None and len(df):
                    break
            except Exception as e:
                print(f"daily bars for {sym} on {feed}: {str(e)[:100]}", flush=True)
        if df is None or df.empty:
            return pd.DataFrame(columns=["close", "high"])
        df = df.droplevel(0)[["close", "high"]].astype(float)
        df.index = [x.date() for x in df.index.tz_convert("America/New_York")]
        return df[[d < t.date() for d in df.index]]

    def close_options(self):
        """Close option positions only, leaving any share position alone."""
        for symbol, _, _ in self.option_positions():
            try:
                self.trading.close_position(symbol)
            except Exception as e:
                print(f"could not close {symbol}: {str(e)[:120]}", flush=True)

    def history_bars(self, sym: str, days: int) -> pd.DataFrame:
        """Full-market 5-minute bars for recent sessions (the free plan allows these once 15 minutes old)."""
        from alpaca.data.enums import DataFeed
        from alpaca.data.requests import StockBarsRequest
        from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
        end = datetime.now(ZoneInfo("UTC")) - timedelta(minutes=16)
        req = StockBarsRequest(symbol_or_symbols=sym, timeframe=TimeFrame(5, TimeFrameUnit.Minute),
                               start=end - timedelta(days=days), end=end, feed=DataFeed.SIP)
        df = self.stocks.get_stock_bars(req).df.droplevel(0)[["open", "high", "low", "close", "volume"]].astype(float)
        df.index = df.index.tz_convert("America/New_York")
        return df.between_time("09:30", "15:55")

    def _market(self, sym: str, qty: int) -> float:
        from alpaca.trading.enums import OrderSide, TimeInForce
        from alpaca.trading.requests import MarketOrderRequest
        order = self.trading.submit_order(MarketOrderRequest(
            symbol=sym, qty=abs(qty), side=OrderSide.BUY if qty > 0 else OrderSide.SELL, time_in_force=TimeInForce.DAY))
        order = self._wait(order.id, 60)
        px = float(order.filled_avg_price or 0)
        return px if px > 0 else self.last_price(sym)

    def _held(self, sym: str) -> float:
        """The account's net shares in a symbol (negative when short). Several bots can share one symbol."""
        try:
            pos = self.trading.get_open_position(sym)
        except Exception:
            return 0.0
        q = abs(float(pos.qty))
        return -q if "short" in str(pos.side).lower() else q

    def trade_shares(self, sym: str, qty: int) -> float:
        """Market order for shares (negative qty sells or shorts). Returns the fill price.
        Bots share one paper account, so one bot's order can take the account's net position through zero
        (say the account is long 5 and this bot sells 7). If the broker refuses that as a single order, it
        is sent as two: first to flat, then the rest."""
        try:
            return self._market(sym, qty)
        except OrderUnknown:
            raise                                  # it may have filled: sending it again could double the trade
        except Exception as first:
            held = self._held(sym)
            if held and (held > 0) != (qty > 0) and abs(qty) > abs(held):
                print(f"order for {qty} {sym} refused ({first}); splitting around the account's {held:g}", flush=True)
                rest = qty + held
                a = self._market(sym, int(-held))
                b = self._market(sym, int(rest))
                return (a * abs(held) + b * abs(rest)) / abs(qty)
            raise

    def trade_shares_limit(self, sym: str, qty: int, limit: float, wait: int = 20):
        """A limit order at `limit` for up to `wait` seconds, then a market order for whatever is left, so the
        trade is always done. Returns (average fill price, shares filled at the limit). If the broker refuses
        the limit order, the whole trade goes as a market order."""
        from alpaca.trading.enums import OrderSide
        done, px = 0, 0.0
        try:
            done, px = self._limit(sym, abs(int(qty)), OrderSide.BUY if qty > 0 else OrderSide.SELL, limit, wait)
        except OrderUnknown:
            raise
        except Exception as e:
            print(f"limit order for {qty} {sym} at {limit:.2f} refused ({str(e)[:100]}); using a market order", flush=True)
            done, px = 0, 0.0
        rest = abs(int(qty)) - done
        if rest <= 0:
            return px, done
        mpx = self.trade_shares(sym, rest if qty > 0 else -rest)
        return (px * done + mpx * rest) / abs(int(qty)), done

    def option_positions(self):
        out = []
        for p in self.trading.get_all_positions():
            if parse_occ(p.symbol):
                out.append((p.symbol, int(float(p.qty)), float(p.avg_entry_price)))
        return out


# ------------------------------------------------------------ logs

def _append(path: Path, fields, row: dict):
    path.parent.mkdir(exist_ok=True)
    new = not path.exists()
    with path.open("a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        if new:
            w.writeheader()
        w.writerow(row)


FILLS = Path("logs/fills.csv")
FILL_FIELDS = ["date", "time", "bot", "symbol", "qty", "kind", "ref_px", "fill_px", "slip_bps"]


def log_fill(bot: str, sym: str, qty: float, kind: str, ref: float, fill: float, when=None):
    """Record what a share order was expected to pay (ref) against what it paid. slip_bps is positive when
    the fill was worse than expected. The audit turns this into the real round-trip cost."""
    try:
        if not ref or not fill or ref <= 0:
            return
        when = when or datetime.now(NY)
        slip = (1 if qty > 0 else -1) * (fill - ref) / ref * 1e4
        _append(FILLS, FILL_FIELDS, dict(date=when.date(), time=f"{when:%H:%M:%S}", bot=bot, symbol=sym, qty=qty,
                                         kind=kind, ref_px=round(ref, 4), fill_px=round(fill, 4), slip_bps=round(slip, 2)))
    except Exception as e:  # measuring must never stop an elf
        print(f"fill not logged: {e}", flush=True)


def elf_name(bot: str) -> str:
    try:
        import json
        reg = json.loads(Path("bots/registry.json").read_text())
        return next((b.get("elf") or bot for b in reg["bots"] if b["id"] == bot), bot)
    except Exception:
        return bot


def push_to_phone(text: str):
    """Send the line straight to Mark's phone through the ntfy app, if the NTFY_TOPIC secret is set.
    The topic name is the only key, so it lives in a repository secret and is never printed."""
    topic = os.environ.get("NTFY_TOPIC", "").strip()
    if not topic:
        return
    try:
        import urllib.request
        plain = text.replace("**", "")
        title = "Money Elves: " + plain.split(":")[0]
        req = urllib.request.Request(f"https://ntfy.sh/{topic}", data=plain.encode(), method="POST",
                                     headers={"Title": title, "Tags": "moneybag"})
        urllib.request.urlopen(req, timeout=10).read()
    except Exception as e:
        print(f"phone alert skipped: {type(e).__name__}", flush=True)


def notify(text: str):
    """Tell Mark about a trade as it happens: a push to his phone (ntfy) and a line on today's "Trades"
    issue on GitHub. For the testing phase. Set TRADE_ALERTS=off in the workflow to silence both.
    Best effort, never blocks."""
    if not os.environ.get("GITHUB_ACTIONS") or os.environ.get("TRADE_ALERTS") == "off":
        return
    push_to_phone(text)
    if not os.environ.get("GH_TOKEN"):
        return
    try:
        import fcntl
        import json
        import subprocess
        today = f"{datetime.now(NY):%Y-%m-%d}"
        with open("/tmp/trades.lock", "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            note = Path("state/parcels_issue.json")
            saved = json.loads(note.read_text()) if note.exists() else {}
            if saved.get("date") != today:
                owner = os.environ.get("GITHUB_REPOSITORY_OWNER", "")
                made = subprocess.run(
                    ["gh", "issue", "create", "--title", f"Trades {today}", "--body",
                     f"@{owner} every trade by the money elves today is posted here as it happens. Paper money only."],
                    capture_output=True, text=True, timeout=30)
                number = made.stdout.strip().rstrip("/").split("/")[-1]
                if not number.isdigit():
                    print(f"alert skipped: {made.stderr[:120]}", flush=True)
                    return
                saved = dict(date=today, number=int(number))
                Path("state").mkdir(exist_ok=True)
                note.write_text(json.dumps(saved))
            subprocess.run(["gh", "issue", "comment", str(saved["number"]), "--body", text],
                           capture_output=True, text=True, timeout=30)
    except Exception as e:
        print(f"alert skipped: {e}", flush=True)


def uk_time(hhmm) -> str:
    """A New York clock time today (10:45 or 10:45:21) as UK time, for anything Mark reads."""
    try:
        from zoneinfo import ZoneInfo
        h, m = int(str(hhmm)[:2]), int(str(hhmm)[3:5])
        t = datetime.now(NY).replace(hour=h, minute=m, second=0, microsecond=0)
        return f"{t.astimezone(ZoneInfo('Europe/London')):%H:%M}"
    except Exception:
        return str(hhmm)[:5]


def notify_trade(row: dict):
    try:
        strike = f" {row['strike']}" if str(row.get("strike", "0")) not in ("0", "0.0", "") else ""
        pnl = float(row["pnl_usd"])
        notify(f"{'Win' if pnl > 0 else 'Loss'}: **{elf_name(row['bot'])}** closed {row['contracts']} {row['symbol']} {row['side']}{strike}: "
               f"**{'+' if pnl > 0 else '-'}${abs(pnl):,.2f}** ({row['reason']}). In {uk_time(row['entry_time'])}, out "
               f"{uk_time(row['exit_time'])} UK time. Pot ${float(row['pot_usd']):,.2f}.")
    except Exception as e:
        print(f"alert skipped: {e}", flush=True)


def to_supabase(table: str, row: dict):
    """Copy a log row to Supabase. Best effort: the CSV in logs/ stays the master record.
    Every closed trade passes through here, so this is also where the phone alert is sent."""
    if table == "paper_trades":
        notify_trade(row)
    url, key = os.environ.get("SUPABASE_URL"), os.environ.get("SUPABASE_KEY")
    if not url or not key:
        return
    try:
        import requests
        r = requests.post(f"{url}/rest/v1/{table}", timeout=10,
                          headers={"apikey": key, "Authorization": f"Bearer {key}",
                                   "Content-Type": "application/json", "Prefer": "return=minimal"},
                          json={k: (None if v == "" else str(v) if not isinstance(v, (int, float)) else v)
                                for k, v in row.items()})
        if r.status_code >= 300:
            print(f"Supabase {table}: HTTP {r.status_code} {r.text[:120]}", flush=True)
    except Exception as e:  # never let logging stop the bot
        print(f"Supabase {table}: {e}", flush=True)


def publish(pos=None, bot: str = None, keep_open_file: bool = False):
    """Refresh the factory dashboard. During a GitHub run it also pushes, so the page updates mid-session."""
    bot = bot or BOT_ID
    if os.environ.get("NO_PUBLISH") == "1":     # an extra run beside the main session: alert only, write nothing
        if pos and not keep_open_file:
            side = pos.get("label") or ("call" if pos.get("direction") == 1 else "put")
            strike = f" {pos['strike']}" if str(pos.get("strike", "0")) not in ("0", "0.0", "") else ""
            notify(f"New trade: **{elf_name(bot)}** is in: {pos['contracts']} {pos['symbol']} {side}{strike} at "
                   f"{pos['entry_px']}, {uk_time(pos['entry_time'])} UK time.")
        return
    try:
        import fcntl
        import json
        import subprocess
        Path("state").mkdir(exist_ok=True)
        open_file = Path(f"state/open_{bot}.json")
        if keep_open_file:
            pass
        elif pos:
            side = pos.get("label") or ("call" if pos.get("direction") == 1 else "put")
            if not open_file.exists():      # a new position, not an update to one already open
                strike = f" {pos['strike']}" if str(pos.get("strike", "0")) not in ("0", "0.0", "") else ""
                notify(f"New trade: **{elf_name(bot)}** is in: {pos['contracts']} {pos['symbol']} {side}{strike} at "
                       f"{pos['entry_px']}, {uk_time(pos['entry_time'])} UK time.")
            open_file.write_text(json.dumps(dict(bot=bot, symbol=pos["symbol"], side=side, strike=pos["strike"],
                                                 contracts=pos["contracts"], entry_time=pos["entry_time"],
                                                 option=pos.get("option"), legs=pos.get("legs"),
                                                 option_entry=pos["entry_px"])))
        elif open_file.exists():
            open_file.unlink()
        with open("/tmp/daybot.lock", "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            subprocess.run(["python", "dashboard.py"], check=False, capture_output=True, timeout=60)
            if os.environ.get("GITHUB_ACTIONS"):
                for cmd in (["git", "config", "user.name", "day-trade-bot"],
                            ["git", "config", "user.email", "actions@users.noreply.github.com"],
                            ["git", "add", "-A", "logs", "state", "docs"],
                            ["git", "commit", "-q", "-m", "Live update"],
                            ["git", "pull", "-q", "--rebase", "--autostash", "-X", "theirs"], ["git", "push", "-q"]):
                    subprocess.run(cmd, check=False, capture_output=True, timeout=60)
    except Exception as e:  # the dashboard must never stop the bot
        print(f"dashboard update skipped: {e}", flush=True)


def heartbeat(bot: str, text: str, symbol: str = None, price: float = None):
    """Tell the dashboard what a bot just checked, even when it did not trade. With a symbol and price the
    page can show what an open trade is worth at that moment."""
    try:
        import json
        Path("state").mkdir(exist_ok=True)
        beat = dict(bot=bot, time=f"{datetime.now(NY):%H:%M}", text=text)
        if symbol and price:
            beat.update(symbol=symbol, price=round(float(price), 2))
        Path(f"state/beat_{bot}.json").write_text(json.dumps(beat))
        f = Path(f"state/open_{bot}.json")
        publish(json.loads(f.read_text()) if f.exists() else None, bot, keep_open_file=True)
    except Exception as e:
        print(f"heartbeat skipped: {e}", flush=True)


def _rows(path: Path):
    return list(csv.DictReader(path.open())) if path.exists() else []


def current_pot(cfg: Config, bot: str = None) -> float:
    bot = bot or BOT_ID
    rows = [r for r in _rows(TRADES) if r.get("bot", "orb-0dte") == bot]
    return float(rows[-1]["pot_usd"]) if rows else cfg.pot_usd


def ran_today(today: str, bot: str = None) -> bool:
    bot = bot or BOT_ID
    return any(r["date"] == today and r.get("bot", "orb-0dte") == bot for r in _rows(DAILY))


def commission(cfg: Config, contracts: int) -> float:
    """Alpaca paper charges nothing. This applies IBKR-style costs so results stay realistic."""
    return max(cfg.commission_min, cfg.commission_per_contract * contracts)


# ------------------------------------------------------------ trading logic

def at(broker, hhmm: str) -> datetime:
    h, m = map(int, hhmm.split(":"))
    return broker.now().replace(hour=h, minute=m, second=0, microsecond=0)


def live_frame(broker, sym: str) -> pd.DataFrame:
    """Completed bars plus one row for the bar now forming, opened at the latest price."""
    df = broker.completed_bars(sym)
    if df.empty:
        return df
    px = broker.last_price(sym)
    nxt = df.index[-1] + pd.Timedelta(minutes=5)
    df.loc[nxt] = [px, px, px, px, 0.0]
    return df


def close_position(broker, cfg, pos, reason, pot, underlying_px=None):
    bid, _ = broker.quote(pos["option"])
    filled, exit_px = broker.sell(pos["option"], pos["contracts"], bid if ok(bid) else 0.01)
    costs = 2 * commission(cfg, pos["contracts"])
    pnl = (exit_px - pos["entry_px"]) * 100 * filled - costs
    pot += pnl
    t = broker.now()
    row = dict(
        bot=BOT_ID, date=t.date(), symbol=pos["symbol"], side="call" if pos["direction"] == 1 else "put",
        strike=pos["strike"], contracts=pos["contracts"], entry_time=pos["entry_time"],
        exit_time=f"{t:%H:%M:%S}", underlying_entry=round(pos["entry"], 2),
        underlying_exit=round(underlying_px, 2) if ok(underlying_px) else "",
        option_entry=pos["entry_px"], option_exit=exit_px, reason=reason,
        costs_usd=round(costs, 2), pnl_usd=round(pnl, 2), pot_usd=round(pot, 2))
    _append(TRADES, TRADE_FIELDS, row)
    to_supabase("paper_trades", row)
    print(f"{t:%H:%M} EXIT {pos['symbol']} {reason} pnl USD {pnl:+.2f} | pot USD {pot:,.0f}", flush=True)
    return pnl, pot


def adopt(broker, cfg):
    """Pick up this bot's own position if an earlier run left it open (crash or restart)."""
    import json
    f = Path(f"state/open_{BOT_ID}.json")
    if not f.exists():
        return None
    mine = json.loads(f.read_text()).get("option")
    held = [h for h in broker.option_positions() if h[0] == mine]
    if not held:
        f.unlink()
        return None
    symbol, qty, entry_px = held[0]
    sym, call, strike = parse_occ(symbol)
    df = broker.completed_bars(sym)
    sig = find_signal(df, cfg) if len(df) else None
    d = 1 if call else -1
    if sig is None or sig["direction"] != d:
        sig = dict(entry=strike, stop=strike, target=strike)  # unknown: close on next check
    print(f"{broker.now():%H:%M} adopted open position {symbol} x{qty}", flush=True)
    return dict(symbol=sym, direction=d, option=symbol, strike=strike, contracts=qty,
                entry=sig["entry"], stop=sig["stop"], target=sig["target"],
                entry_px=entry_px, entry_time="adopted")


def run(broker, cfg: Config) -> str:
    t = broker.now()
    today = str(t.date())
    if ran_today(today):
        return "already ran today"
    if STOP_FILE.exists():
        return "STOP file present, not trading"
    if t < at(broker, "09:00"):
        return "too early, a later scheduled run will trade"
    session = broker.session()
    if session is None:
        return "market closed today"
    if session[1].hour < 16:
        return "early close day, not trading"

    started = f"{t:%H:%M}"
    pot = current_pot(cfg)
    day_start, day_pnl, n_trades, notes = pot, 0.0, 0, []
    done = set()
    pos = adopt(broker, cfg)
    print(f"{t:%H:%M} NY | notional pot USD {pot:,.0f}", flush=True)

    wait = (at(broker, "09:45") - broker.now()).total_seconds()
    if wait > 0:
        broker.sleep(wait + 5)

    while True:
        t = broker.now()
        if pos is not None:
            px = broker.last_price(pos["symbol"])
            d = pos["direction"]
            reason = None
            if t >= at(broker, cfg.flat_time):
                reason = "time"
            elif (d == 1 and px <= pos["stop"]) or (d == -1 and px >= pos["stop"]):
                reason = "stop"
            elif (d == 1 and px >= pos["target"]) or (d == -1 and px <= pos["target"]):
                reason = "target"
            if reason is None:
                broker.sleep(5)  # a slower poll can miss a brief touch of the stop or target
                continue
            pnl, pot = close_position(broker, cfg, pos, reason, pot, px)
            day_pnl += pnl
            n_trades += 1
            pos = None
            publish()

        if t > at(broker, cfg.last_entry):
            break
        if day_pnl <= -cfg.daily_loss_limit_pct * day_start:
            notes.append("daily loss limit hit")
            break

        for sym in cfg.symbols:
            if sym in done:
                continue
            df = live_frame(broker, sym)
            sig = find_signal(df, cfg) if len(df) else None
            if sig is None:
                continue
            done.add(sym)  # first breakout only, taken or not
            if sig["entry_i"] != len(df) - 1:
                notes.append(f"{sym} breakout missed")
                continue
            d = sig["direction"]
            atm = round(sig["entry"] / cfg.strike_step) * cfg.strike_step
            budget = cfg.risk_per_trade_pct * pot
            contracts, why = 0, "no same-day contract"
            for k in range(cfg.max_otm_steps + 1):  # nearest strike to the money that fits the budget
                strike = atm + d * k * cfg.strike_step
                option = occ_symbol(sym, t.date(), strike, d == 1)
                if not broker.tradable(option):
                    continue
                bid, ask = broker.quote(option)
                if not (ok(bid) and ok(ask)):
                    why = "no quote"
                    continue
                contracts = int(budget // (ask * 100 + 2 * commission(cfg, 1)))
                if contracts >= 1:
                    break
                why = f"option USD {ask * 100:.0f} over budget USD {budget:.0f}"
            if contracts < 1:
                notes.append(f"{sym} {why}")
                continue
            if halted(f"{broker.now():%Y-%m-%d}"):
                notes.append(f"{sym} signal, but the desk is halted for new trades")
                continue
            filled, entry_px = broker.buy(option, contracts, ask)
            if filled < 1:
                notes.append(f"{sym} entry not filled")
                continue
            pos = dict(symbol=sym, direction=d, option=option, strike=strike, contracts=filled,
                       entry=sig["entry"], stop=sig["stop"], target=sig["target"],
                       entry_px=entry_px, entry_time=f"{t:%H:%M:%S}")
            print(f"{t:%H:%M} ENTRY {option} x{filled} at {entry_px} | stop {sig['stop']:.2f} "
                  f"target {sig['target']:.2f}", flush=True)
            publish(pos)
            break  # one position at a time

        if pos is None:
            broker.sleep(20)

    row = dict(bot=BOT_ID, date=today, started=started, trades=n_trades, day_pnl_usd=round(day_pnl, 2),
               pot_usd=round(pot, 2), notes="; ".join(notes))
    _append(DAILY, DAILY_FIELDS, row)
    to_supabase("paper_daily", row)
    return f"session done: {n_trades} trades, day pnl USD {day_pnl:+.2f}, pot USD {pot:,.0f}"


def flatten(broker, options_only: bool = False):
    """Safety net: close anything still open, long or short. Runs after every session, even a failed one."""
    held = broker.option_positions()
    if held:
        print("FLATTEN: closing " + ", ".join(f"{s} x{q}" for s, q, _ in held) + ". Not in the trade log; check it.", flush=True)
    if options_only:
        broker.close_options()
    else:
        keep = swing_holdings()
        if keep:
            # Rule 20: everything is closed except the shares the swing elves' own records show.
            left = broker.close_all_except(keep)
            print(f"FLATTEN: closed everything except rule 20 holdings. Recorded {keep}, left open {left}.", flush=True)
        else:
            if keep is None:
                print("FLATTEN: a swing state file could not be read, so NOTHING is kept. Closing everything.", flush=True)
            broker.close_all()
    for f in Path("state").glob("open_*.json"):
        if not (options_only and f.name.startswith(("open_noise-", "open_late-", "open_range-"))):
            f.unlink()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--flatten", action="store_true")
    p.add_argument("--flatten-options", action="store_true")
    a = p.parse_args()
    if not os.environ.get("ALPACA_API_KEY") or not os.environ.get("ALPACA_SECRET_KEY"):
        raise SystemExit("Alpaca keys are not set. Add ALPACA_API_KEY and ALPACA_SECRET_KEY as repository secrets.")
    b = AlpacaBroker()
    if a.flatten_options:
        flatten(b, options_only=True)
    elif a.flatten:
        flatten(b)
    else:
        print(run(b, Config()), flush=True)
