"""Stage one backtester: SPY, QQQ and IWM intraday options bot.

Signals come from 5-minute bars of the underlying (opening range breakout,
filtered by VWAP). Each signal is expressed as a same-day call or put, either
outright or as a debit spread. Option prices are MODELLED with Black-Scholes
because historical option quotes are not available at this stage. Treat the
results as a screen, not as proof. Paper trading is the real test.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, asdict
from pathlib import Path

import numpy as np
import pandas as pd

TZ = "America/New_York"
MINUTES_PER_YEAR = 252 * 390


@dataclass
class Config:
    symbols: tuple = ("SPY", "QQQ", "IWM")
    # Capital and risk
    pot_gbp: float = 3000.0          # notional paper pot
    gbp_usd: float = 1.30            # assumption: update to the live rate
    risk_per_trade_pct: float = 0.05  # max loss per trade, about GBP 150 on GBP 3,000
    daily_loss_limit_pct: float = 0.10
    # Strategy
    or_minutes: int = 15             # opening range length
    last_entry: str = "11:30"        # no new trades after this (New York time)
    flat_time: str = "15:15"         # everything closed by this time (Alpaca cuts off same-day options at 15:30)
    target_r: float = 2.0            # profit target as a multiple of risk
    max_hold_min: int | None = None  # optional time stop: exit this many minutes after entry
    # Option structure
    structure: str = "long_option"   # "long_option" or "debit_spread"
    spread_width_pct: float = 0.005  # short strike distance, as a share of spot
    spread_width_usd: float | None = None  # fixed width in USD; overrides the pct
    strike_step: float = 1.0
    max_otm_steps: int = 3           # if the at-the-money option is over budget, try up to 3 strikes further out
    dte: int = 0                     # 0 = same-day expiry
    # Pricing and cost assumptions
    iv_mult: float = 1.15            # implied vol = 20-day realised vol x this
    min_iv: float = 0.10
    risk_free: float = 0.04
    half_spread: float = 0.02        # USD per share, per leg, each way
    slippage_pct: float = 0.01       # share of premium, per leg, each way
    commission_per_contract: float = 0.65
    commission_min: float = 1.00     # per order leg
    # Gate thresholds
    gate_min_trades: int = 100
    gate_profit_factor: float = 1.3
    gate_max_drawdown: float = 0.25
    oos_fraction: float = 0.30       # last 30% of days held back as a check

    @property
    def pot_usd(self) -> float:
        return self.pot_gbp * self.gbp_usd


# ---------------------------------------------------------------- data

def load_bars(path: str | Path) -> pd.DataFrame:
    """Load 5-minute bars from CSV: timestamp, open, high, low, close, volume."""
    df = pd.read_csv(path)
    df.columns = [c.strip().lower() for c in df.columns]
    ts = pd.to_datetime(df["timestamp"], utc=True).dt.tz_convert(TZ)
    df = df.assign(timestamp=ts).set_index("timestamp").sort_index()
    df = df[["open", "high", "low", "close", "volume"]].astype(float)
    df = df.between_time("09:30", "15:55")  # regular session only
    return df[~df.index.duplicated()]


def synthetic_bars(days: int = 300, start_price: float = 500.0, seed: int = 1) -> pd.DataFrame:
    """Random-walk bars for testing the code only. Results on these mean nothing."""
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2025-01-02", periods=days)
    rows, price = [], start_price
    for d in dates:
        idx = pd.date_range(f"{d.date()} 09:30", periods=78, freq="5min", tz=TZ)
        day_vol = 0.01 * rng.uniform(0.6, 1.8)
        shape = 1.6 - np.abs(np.linspace(-1, 1, 78)) * -0.8  # busier open and close
        rets = rng.normal(0, day_vol / math.sqrt(78), 78) * shape / shape.mean()
        price *= math.exp(rng.normal(0, 0.004))  # overnight gap
        for t, r in zip(idx, rets):
            o = price
            c = o * math.exp(r)
            wick = abs(r) * 0.5 + 0.0002
            rows.append((t, o, max(o, c) * (1 + wick), min(o, c) * (1 - wick), c,
                         rng.integers(50_000, 500_000)))
            price = c
    df = pd.DataFrame(rows, columns=["timestamp", "open", "high", "low", "close", "volume"])
    return df.set_index("timestamp")


# ---------------------------------------------------------------- pricing

def _ncdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def bs_price(spot: float, strike: float, t_years: float, iv: float, r: float, call: bool) -> float:
    if t_years <= 0 or iv <= 0:
        return max(spot - strike, 0.0) if call else max(strike - spot, 0.0)
    sq = iv * math.sqrt(t_years)
    d1 = (math.log(spot / strike) + (r + 0.5 * iv * iv) * t_years) / sq
    d2 = d1 - sq
    if call:
        return spot * _ncdf(d1) - strike * math.exp(-r * t_years) * _ncdf(d2)
    return strike * math.exp(-r * t_years) * _ncdf(-d2) - spot * _ncdf(-d1)


def minutes_to_expiry(ts: pd.Timestamp, dte: int) -> float:
    close = ts.normalize() + pd.Timedelta(hours=16)
    return max((close - ts).total_seconds() / 60.0, 0.0) + dte * 390


def structure_value(cfg: Config, spot: float, long_k: float, short_k: float | None,
                    ts: pd.Timestamp, iv: float, call: bool) -> float:
    t = minutes_to_expiry(ts, cfg.dte) / MINUTES_PER_YEAR
    v = bs_price(spot, long_k, t, iv, cfg.risk_free, call)
    if short_k is not None:
        v -= bs_price(spot, short_k, t, iv, cfg.risk_free, call)
    return max(v, 0.0)


def trade_costs(cfg: Config, premium: float, legs: int, contracts: int) -> float:
    """Cost of one side (entry or exit) in USD."""
    per_share = cfg.half_spread * legs + cfg.slippage_pct * premium
    commission = legs * max(cfg.commission_min, cfg.commission_per_contract * contracts)
    return per_share * 100 * contracts + commission


# ---------------------------------------------------------------- strategy

def daily_iv(bars: pd.DataFrame, cfg: Config) -> pd.Series:
    """Implied vol proxy per day, using only information up to the prior close."""
    closes = bars["close"].groupby(bars.index.date).last()
    rv = np.log(closes).diff().rolling(20).std() * math.sqrt(252)
    return (rv * cfg.iv_mult).clip(lower=cfg.min_iv).shift(1)


def find_signal(day: pd.DataFrame, cfg: Config):
    """Return the first opening range breakout of the day, or None."""
    n_or = cfg.or_minutes // 5
    if len(day) < n_or + 2:
        return None
    orng = day.iloc[:n_or]
    hi, lo = orng["high"].max(), orng["low"].min()
    mid = (hi + lo) / 2
    typical = (day["high"] + day["low"] + day["close"]) / 3
    vwap = (typical * day["volume"]).cumsum() / day["volume"].cumsum()
    last_entry = pd.Timestamp(f"{day.index[0].date()} {cfg.last_entry}", tz=TZ)
    for i in range(n_or, len(day) - 1):
        ts = day.index[i]
        if ts > last_entry:
            return None
        c = day["close"].iloc[i]
        direction = 1 if (c > hi and c > vwap.iloc[i]) else -1 if (c < lo and c < vwap.iloc[i]) else 0
        if direction:
            entry_i = i + 1  # enter on the next bar's open, never the signal bar
            entry = day["open"].iloc[entry_i]
            risk = abs(entry - mid)
            if risk <= 0:
                return None
            return dict(direction=direction, entry_i=entry_i, entry=entry, stop=mid,
                        target=entry + direction * cfg.target_r * risk)
    return None


def walk_exit(day: pd.DataFrame, sig: dict, cfg: Config):
    """Follow the underlying to the stop, target or time exit."""
    flat = pd.Timestamp(f"{day.index[0].date()} {cfg.flat_time}", tz=TZ)
    d = sig["direction"]
    entry_ts = day.index[sig["entry_i"]]
    for i in range(sig["entry_i"], len(day)):
        ts, bar = day.index[i], day.iloc[i]
        if ts >= flat:  # time exit comes first: no stop or target can be claimed after it
            return ts, bar["open"], "time"
        if cfg.max_hold_min and ts >= entry_ts + pd.Timedelta(minutes=cfg.max_hold_min):
            return ts, bar["open"], "timestop"
        hit_stop = bar["low"] <= sig["stop"] if d == 1 else bar["high"] >= sig["stop"]
        hit_target = bar["high"] >= sig["target"] if d == 1 else bar["low"] <= sig["target"]
        if hit_stop:  # if both are hit in one bar, assume the stop came first
            return ts + pd.Timedelta(minutes=5), sig["stop"], "stop"
        if hit_target:
            return ts + pd.Timedelta(minutes=5), sig["target"], "target"
    return day.index[-1] + pd.Timedelta(minutes=5), day["close"].iloc[-1], "time"


def candidate_trades(symbol: str, bars: pd.DataFrame, cfg: Config) -> list[dict]:
    iv_by_day = daily_iv(bars, cfg)
    out = []
    for date, day in bars.groupby(bars.index.date):
        iv = iv_by_day.get(date)
        if iv is None or np.isnan(iv):
            continue
        sig = find_signal(day, cfg)
        if sig is None:
            continue
        exit_ts, exit_px, reason = walk_exit(day, sig, cfg)
        out.append(dict(symbol=symbol, date=date, entry_ts=day.index[sig["entry_i"]],
                        exit_ts=exit_ts, exit_px=exit_px, reason=reason, iv=iv, **sig))
    return out


# ---------------------------------------------------------------- backtest

def run_backtest(data: dict[str, pd.DataFrame], cfg: Config) -> tuple[pd.DataFrame, dict]:
    cands = [t for s, b in data.items() for t in candidate_trades(s, b, cfg)]
    cands.sort(key=lambda t: t["entry_ts"])
    equity = cfg.pot_usd
    trades, skipped = [], dict(unaffordable=0, daily_limit=0, already_in_trade=0)
    day, day_pnl, day_start, busy_until = None, 0.0, equity, None

    for c in cands:
        if c["date"] != day:
            day, day_pnl, day_start, busy_until = c["date"], 0.0, equity, None
        if day_pnl <= -cfg.daily_loss_limit_pct * day_start:
            skipped["daily_limit"] += 1
            continue
        if busy_until is not None and c["entry_ts"] < busy_until:
            skipped["already_in_trade"] += 1  # one position at a time
            continue

        call = c["direction"] == 1
        step = cfg.strike_step
        atm = round(c["entry"] / step) * step
        budget = cfg.risk_per_trade_pct * equity
        steps = range(cfg.max_otm_steps + 1) if cfg.structure == "long_option" else range(1)
        contracts = 0
        for k in steps:  # nearest strike to the money that fits the risk budget
            long_k = atm + (k * step if call else -k * step)
            short_k, legs = None, 1
            if cfg.structure == "debit_spread":
                width = cfg.spread_width_usd or max(step, round(c["entry"] * cfg.spread_width_pct / step) * step)
                short_k, legs = long_k + (width if call else -width), 2
            debit = structure_value(cfg, c["entry"], long_k, short_k, c["entry_ts"], c["iv"], call)
            cost_one = trade_costs(cfg, debit, legs, 1)
            contracts = int(budget // (debit * 100 + 2 * cost_one)) if debit > 0.01 else 0
            if contracts >= 1:
                break
        if contracts < 1:
            skipped["unaffordable"] += 1
            continue

        exit_val = structure_value(cfg, c["exit_px"], long_k, short_k, c["exit_ts"], c["iv"], call)
        costs = trade_costs(cfg, debit, legs, contracts) + trade_costs(cfg, exit_val, legs, contracts)
        gross = (exit_val - debit) * 100 * contracts
        pnl = max(gross - costs, -(debit * 100 * contracts + costs))
        equity += pnl
        day_pnl += pnl
        busy_until = c["exit_ts"]
        trades.append(dict(symbol=c["symbol"], date=c["date"], entry_ts=c["entry_ts"],
                           exit_ts=c["exit_ts"], side="call" if call else "put",
                           long_strike=long_k, short_strike=short_k, contracts=contracts,
                           underlying_entry=round(c["entry"], 2), underlying_exit=round(c["exit_px"], 2),
                           debit=round(debit, 3), exit_value=round(exit_val, 3), reason=c["reason"],
                           gross_usd=round(gross, 2), costs_usd=round(costs, 2),
                           pnl_usd=round(pnl, 2), equity_usd=round(equity, 2)))

    tdf = pd.DataFrame(trades)
    return tdf, summarise(tdf, cfg, skipped)


def _stats(pnl: pd.Series) -> dict:
    wins, losses = pnl[pnl > 0], pnl[pnl <= 0]
    gl = -losses.sum()
    return dict(trades=int(len(pnl)), net_usd=round(float(pnl.sum()), 2),
                win_rate=round(float((pnl > 0).mean()), 3) if len(pnl) else 0.0,
                avg_win_usd=round(float(wins.mean()), 2) if len(wins) else 0.0,
                avg_loss_usd=round(float(losses.mean()), 2) if len(losses) else 0.0,
                profit_factor=round(float(wins.sum() / gl), 2) if gl > 0 else float("inf"))


def summarise(tdf: pd.DataFrame, cfg: Config, skipped: dict) -> dict:
    if tdf.empty:
        return dict(trades=0, skipped=skipped, gate="FAIL", gate_reasons=["no trades"])
    s = _stats(tdf["pnl_usd"])
    curve = pd.concat([pd.Series([cfg.pot_usd]), tdf["equity_usd"]], ignore_index=True)
    s["max_drawdown"] = round(float((1 - curve / curve.cummax()).max()), 3)
    s["start_usd"], s["end_usd"] = round(cfg.pot_usd, 2), float(tdf["equity_usd"].iloc[-1])
    s["return_pct"] = round((s["end_usd"] / s["start_usd"] - 1) * 100, 1)
    s["total_costs_usd"] = round(float(tdf["costs_usd"].sum()), 2)
    s["gross_usd"] = round(float(tdf["gross_usd"].sum()), 2)
    s["by_symbol"] = {k: _stats(g["pnl_usd"]) for k, g in tdf.groupby("symbol")}
    days = sorted(tdf["date"].unique())
    cut = days[int(len(days) * (1 - cfg.oos_fraction))] if len(days) > 3 else days[-1]
    s["in_sample"] = _stats(tdf.loc[tdf["date"] < cut, "pnl_usd"])
    s["out_of_sample"] = _stats(tdf.loc[tdf["date"] >= cut, "pnl_usd"])
    s["skipped"] = skipped

    reasons = []
    if s["trades"] < cfg.gate_min_trades:
        reasons.append(f"only {s['trades']} trades, need {cfg.gate_min_trades}")
    if s["net_usd"] <= 0:
        reasons.append("net loss after costs")
    if s["profit_factor"] < cfg.gate_profit_factor:
        reasons.append(f"profit factor {s['profit_factor']} below {cfg.gate_profit_factor}")
    if s["max_drawdown"] > cfg.gate_max_drawdown:
        reasons.append(f"drawdown {s['max_drawdown']:.0%} above {cfg.gate_max_drawdown:.0%}")
    if s["out_of_sample"]["net_usd"] <= 0:
        reasons.append("held-back period lost money")
    s["gate"], s["gate_reasons"] = ("PASS" if not reasons else "FAIL"), reasons
    s["config"] = asdict(cfg)
    return s
