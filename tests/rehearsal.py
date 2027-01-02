"""Dress rehearsal: every share elf in ONE made-up account on ONE clock, with the floor watch, the close-out and the
audit's checks each day.

    python tests/rehearsal.py            # about 12 sessions
    python tests/rehearsal.py --days 25

Each elf's own test runs it alone. This runs them together, as they run on the day: eleven elves, five funds, four
of them on QQQ and three on SPY. It checks, every session:
  1. each elf makes exactly the trades it makes when it has the account to itself;
  2. the floor watch sees no difference between the account and the elves' records;
  3. after the close-out the account holds the swing elves' recorded shares and nothing else;
  4. every order the broker took is in the logs (the audit's own reconcile).
Then three bad days are staged: a desk halt (rule 21), a stray order from outside, and a 2% loss.
The option elves are not in it: their contracts never net against shares, and their own tests cover them.
Prices are made up. Results mean nothing; only the machinery is under test.
"""
import argparse
import json
import os
import sys
import tempfile
import threading
from datetime import timedelta
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit  # noqa: E402
import floor_watch as fw  # noqa: E402
import noise_bot as nb  # noqa: E402
import paper_bot as pb  # noqa: E402
import range_bot as rb  # noqa: E402
import swing_bot as sw  # noqa: E402
from engine import Config  # noqa: E402
from test_batch9 import fine_walk_bars  # noqa: E402

NY = "America/New_York"
DAY = {"noise-qqq": "QQQ", "noise-tsla": "TSLA", "noise-smh": "SMH", "range-spy": "SPY", "range-qqq": "QQQ",
       "range-iwm": "IWM", "range-iwm-spy": "IWM", "range-spy-limit": "SPY", "range-qqq-limit": "QQQ"}
SWING = ("bounce-spy", "bounce-qqq")


class Clock:
    """One clock for every elf. Exactly one elf runs at a time; when it sleeps, the clock moves to whoever wakes next."""
    def __init__(self, t):
        self.t, self.wake, self.go, self.back, self.dead, self.errors = t, {}, {}, threading.Semaphore(0), set(), {}

    def start(self, name, fn, at):
        self.wake[name], self.go[name] = at, threading.Semaphore(0)

        def body():
            self.go[name].acquire()
            try:
                fn()
            except Exception as e:                       # an elf that raises has failed its step; the day goes on
                self.errors[name] = f"{type(e).__name__}: {str(e)[:160]}"
            finally:
                self.dead.add(name)
                self.back.release()
        threading.Thread(target=body, daemon=True).start()

    def sleep(self, name, s):
        self.wake[name] = self.t + timedelta(seconds=max(s, 0))
        self.back.release()
        self.go[name].acquire()

    def run(self):
        while True:
            live = [n for n in self.wake if n not in self.dead]
            if not live:
                return
            n = min(live, key=lambda x: (self.wake[x], x))
            self.t = max(self.t, self.wake[n])
            self.go[n].release()
            self.back.acquire()


class World:
    def __init__(self, bars, cfg):
        self.bars, self.cfg, self.account, self.orders, self.day_pnl, self.clock = bars, cfg, {}, [], 0.0, None
        self.daily = {s: pd.DataFrame(dict(close=b.groupby(b.index.date)["close"].last(), high=b.groupby(b.index.date)["high"].max()))
                      for s, b in bars.items()}
        self.trading = NS(get_all_positions=self.positions, cancel_orders=lambda: None, close_position=self.close_position,
                          get_account=lambda: NS(equity=str(100000 + self.day_pnl), last_equity="100000"))

    def positions(self):
        return [NS(symbol=s, qty=str(abs(q)), side="PositionSide.SHORT" if q < 0 else "PositionSide.LONG")
                for s, q in self.account.items() if q]

    def fill(self, sym, qty, px, who):
        self.account[sym] = self.account.get(sym, 0) + qty
        self.orders.append(dict(symbol=sym, filled=float(abs(qty)), who=who, t=self.clock.t))
        return px

    def close_position(self, sym):
        if self.account.get(sym):
            self.fill(sym, -self.account[sym], 0.0, "close-out")


class Seat:
    """One elf's view of the shared account and clock."""
    def __init__(self, world, name):
        self.w, self.name, self.trading = world, name, world.trading

    def now(self):
        return self.w.clock.t

    def sleep(self, s):
        self.w.clock.sleep(self.name, s)

    def session(self):
        t = self.now()
        return t.replace(hour=9, minute=30, second=0), t.replace(hour=16, minute=0, second=0)

    def _today(self, sym):
        b = self.w.bars[sym]
        return b[b.index.date == self.now().date()]

    def completed_bars(self, sym):
        df = self._today(sym)
        return df[df.index + pd.Timedelta(minutes=5) <= pd.Timestamp(self.now())].copy()

    def recent_bars(self, sym, days):
        b = self.w.bars[sym]
        return b[b.index + pd.Timedelta(minutes=5) <= pd.Timestamp(self.now())]

    def history_bars(self, sym, days):
        b = self.w.bars[sym]
        return b[b.index.date < self.now().date()]

    def last_price(self, sym):
        df = self._today(sym)
        cur = df[df.index <= pd.Timestamp(self.now())]
        if cur.empty:
            return float(df["open"].iloc[0])
        bar, start = cur.iloc[-1], cur.index[-1]
        frac = min((pd.Timestamp(self.now()) - start).total_seconds() / 300, 1.0)
        pts = [bar["open"], bar["low"], bar["high"], bar["close"]]
        i = min(int(frac * 3), 2)
        return float(pts[i] + (pts[i + 1] - pts[i]) * (frac * 3 - i))

    def _price(self, sym):
        df = self._today(sym)
        cur = df[df.index <= pd.Timestamp(self.now())]
        if len(cur) and (pd.Timestamp(self.now()) - cur.index[-1]).total_seconds() <= 30:
            return float(cur["open"].iloc[-1])
        return self.last_price(sym)

    def trade_shares(self, sym, qty):
        return self.w.fill(sym, int(qty), self._price(sym), self.name)

    _market = trade_shares

    def trade_shares_limit(self, sym, qty, limit, wait=20):
        last = self.last_price(sym)
        if (qty > 0 and last <= limit + 1e-9) or (qty < 0 and last >= limit - 1e-9):
            return self.trade_shares(sym, qty), abs(qty)
        self.sleep(wait)
        return self.trade_shares(sym, qty), 0

    def trade_shares_filled(self, sym, qty, wait=60):
        return self.trade_shares(sym, qty), int(qty)

    def held(self, sym):
        return self.w.account.get(sym, 0)

    def daily_history(self, sym, days=120):
        d = self.w.daily[sym]
        return d[[x < self.now().date() for x in d.index]].tail(80)

    def today_range(self, sym):
        df = self.completed_bars(sym)
        return (float(df["high"].max()), float(df["low"].min())) if len(df) else None


def quiet():
    def publish(pos=None, bot=None, keep_open_file=False):
        f = Path(f"state/open_{bot}.json")
        if keep_open_file:
            return
        Path("state").mkdir(exist_ok=True)
        if pos:
            f.write_text(json.dumps(dict(bot=bot, symbol=pos["symbol"], side=pos.get("label"), strike=pos["strike"], contracts=pos["contracts"])))
        elif f.exists():
            f.unlink()
    pb.publish, pb.to_supabase, pb.heartbeat = publish, (lambda table, row: None), (lambda *a, **k: None)


def session(world, day, elves, said, alerts, at_10=None, watch=True):
    """One session as the two jobs run it: morning to 15:10, hand-over, afternoon, swing decision, close-out."""
    cfg, at = world.cfg, lambda hhmm: pd.Timestamp(f"{day} {hhmm}", tz=NY).to_pydatetime()
    Path("state").mkdir(exist_ok=True)
    Path("state/today.json").write_text(json.dumps(dict(checked=f"{day} 13:20 UTC", allowed=list(elves))))
    out = {}
    runner = lambda b: (nb if b.startswith("noise") else rb)

    def part(start, until, resume):
        c = world.clock = Clock(at(start))
        for b in (x for x in elves if x in DAY):
            seat = Seat(world, b)
            c.start(b, (lambda b=b, seat=seat: out.__setitem__((b, resume), runner(b).run(seat, cfg, b, until=None if resume else "15:10", resume=resume))), at(start))
        if watch:
            c.start("~watch", lambda: fw.watch(Seat(world, "~watch"), until, say=said.append, alert=alerts.append), at("09:35" if not resume else start))
        if at_10 and not resume:
            c.start("~event", lambda: at_10(world), at("10:00"))
        if resume:
            for b in (x for x in elves if x in SWING):
                seat = Seat(world, b)
                c.start(b, (lambda b=b, seat=seat: out.__setitem__((b, True), sw.run(seat, cfg, b))), at("15:51"))
        c.run()
        return dict(c.errors)
    errors = part("09:20", "15:08", False)
    errors.update(part("15:12", "15:48", True))
    world.clock = Clock(at("15:57"))
    closer = pb.AlpacaBroker.__new__(pb.AlpacaBroker)
    closer.trading = world.trading
    closer._market = lambda s, q: world.fill(s, int(q), 0.0, "close-out")
    closer.option_positions = lambda: []
    closer.close_all = lambda: [world.close_position(s) for s in list(world.account)]
    pb.flatten(closer)
    return out, errors


def trades_of(path=None):
    p = path or pb.TRADES
    if not Path(p).exists():
        return pd.DataFrame(columns=pb.TRADE_FIELDS)
    return pd.read_csv(p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=12)
    a = ap.parse_args()
    cfg = Config()
    quiet()
    pb.notify = lambda text: None
    bars = {s: fine_walk_bars(days=45 + a.days + 4, seed=k) for k, s in enumerate(("SPY", "QQQ", "IWM", "TSLA", "SMH"), start=11)}
    all_days = sorted(set(bars["SPY"].index.date))
    days = all_days[45:45 + a.days]
    elves = list(DAY) + list(SWING)
    home, problems = os.getcwd(), []
    key = ["bot", "date", "symbol", "side", "contracts", "entry_time", "exit_time", "underlying_entry", "underlying_exit", "reason", "pnl_usd"]

    # A. Each elf alone, with the account to itself.
    solo = []
    for b in elves:
        os.chdir(tempfile.mkdtemp())
        w = World(bars, cfg)
        for d in days:
            session(w, d, [b], [], [], watch=False)
        solo.append(trades_of())
    solo = pd.concat(solo, ignore_index=True)

    # B. All together in one account.
    os.chdir(tempfile.mkdtemp())
    w = World(bars, cfg)
    said, alerts, shared_fund_days, peak = [], [], 0, 0
    for d in days:
        n0 = len(w.orders)
        out, errors = session(w, d, elves, said, alerts)
        for b, e in errors.items():
            problems.append(f"{d} {b} failed: {e}")
        keep = pb.swing_holdings()
        now_open = {s: q for s, q in w.account.items() if q}
        for line in audit.positions_verdict(now_open, keep):
            problems.append(f"{d} after the close-out: {line}")
        todays = [o for o in w.orders[n0:] if o["who"] != "close-out"]
        t = trades_of()
        day_trades = t[(t.date.astype(str) == str(d)) & ~t.bot.str.startswith(audit.SWING_PREFIX)].to_dict("records")
        for r in audit.reconcile(todays, day_trades, audit.swing_orders(d)):
            if r[3] != "matches":
                problems.append(f"{d} audit: {r}")
        if any(o["who"] == "close-out" for o in w.orders[n0:]):
            problems.append(f"{d} the close-out had to close something an elf left open: {[o for o in w.orders[n0:] if o['who'] == 'close-out']}")
        by = {}
        for o in todays:
            by.setdefault(o["symbol"], set()).add(o["who"])
        shared_fund_days += sum(len(v) > 1 for v in by.values())
    fleet = trades_of()
    for line in said:
        if "FLOOR WATCH" in line or "could not" in line:
            problems.append(line)
    if alerts:
        problems.append(f"{len(alerts)} alerts on clean days: {alerts[:2]}")
    a_, b_ = (x[key].astype(str).sort_values(key).reset_index(drop=True) for x in (solo, fleet))
    if len(a_) != len(b_) or not (a_ == b_).all().all():
        diff = pd.concat([a_, b_]).drop_duplicates(keep=False)
        problems.append(f"sharing the account changed {len(diff)} trade rows, e.g. {diff.head(4).to_dict('records')}")
    checks = sum("floor watch:" in x and "matches" in x for x in said)

    # C. Three bad days, on the session after the last clean one.
    bad = all_days[45 + a.days]
    stage = []

    def staged(name, event, expect):
        os.chdir(tempfile.mkdtemp())
        w2 = World(bars, cfg)
        for d in days[-3:]:                               # warm up so elves have history and state
            session(w2, d, elves, [], [], watch=False)
        s2, al2 = [], []
        before = len(trades_of())
        session(w2, bad, elves, s2, al2, at_10=event)
        t2 = trades_of().iloc[before:]
        ok, detail = expect(w2, s2, al2, t2)
        stage.append((name, ok, detail))
        if not ok:
            problems.append(f"staged day '{name}': {detail}")

    normal = []
    staged("no event (control)", None, lambda w2, s2, al2, t2: (normal.append(t2) or True, f"{len(t2)} exits, {(t2.entry_time >= '10:00:00').sum()} entered after 10:00"))
    late = int((normal[0].entry_time >= "10:00:00").sum())

    def halt(w2):
        pb.halt_new("rehearsal: Mark's stop", str(bad), "10:00")
    staged("desk halt at 10:00", halt, lambda w2, s2, al2, t2: (
        not (t2[~t2.bot.str.startswith("bounce-")].entry_time >= "10:00:00").any() and not audit.positions_verdict({s: q for s, q in w2.account.items() if q}, pb.swing_holdings()),
        f"{(t2.entry_time >= '10:00:00').sum()} entries after 10:00 (a normal day has {late}); trades open at 10:00 still closed; account matches the records"))

    def stray(w2):
        w2.fill("QQQ", -3, 0.0, "outside")
    staged("3 QQQ sold from outside at 10:00", stray, lambda w2, s2, al2, t2: (
        sum("holds" in x and "QQQ" in x for x in al2) >= 1 and any("halted for new trades" in x for x in al2) and bool(pb.halted(str(bad))),
        f"alert at {next((x[:5] for x in s2 if 'FLOOR WATCH Floor watch' in x), 'never')} New York, halt at {next((x[:5] for x in s2 if 'halted for new trades' in x), 'never')}"))

    def loss(w2):
        w2.day_pnl = -0.021 * fw.money_at_work(cfg)
    staged("desk down 2.1% at 10:00", loss, lambda w2, s2, al2, t2: (
        any("2%" in x for x in al2) and bool(pb.halted(str(bad))) and not (t2[~t2.bot.str.startswith("bounce-")].entry_time >= "10:10:00").any(),
        f"halt at {next((x[:5] for x in s2 if 'halted for new trades' in x), 'never')} New York; no entries after"))

    os.chdir(home)
    print(f"Dress rehearsal: {len(elves)} elves, {len(days)} sessions, one account, one clock.")
    print(f"  trades closed: {len(fleet)} (alone: {len(solo)}); orders at the broker: {len(w.orders)}")
    print(f"  fund-days on which two or more elves traded the same fund: {shared_fund_days}")
    print(f"  floor watch checks that matched: {checks}; alerts on clean days: {len(alerts)}")
    print(f"  swing trades: {int(fleet.bot.str.startswith('bounce-').sum())}; shares held at the end: {pb.swing_holdings() if False else dict((s, q) for s, q in w.account.items() if q)}")
    for name, ok, detail in stage:
        print(f"  staged: {name}: {'as it should' if ok else 'WRONG'} ({detail})")
    if problems:
        print(f"PROBLEMS ({len(problems)}):")
        for p in problems[:25]:
            print("  -", str(p)[:400])
        raise SystemExit(1)
    print("Rehearsal clean: sharing the account changed no trade, the watch saw no difference, every close-out left only recorded shares.")


if __name__ == "__main__":
    main()
