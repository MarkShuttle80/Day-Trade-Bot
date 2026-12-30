"""Run the stage one backtest.

    python run_backtest.py --data data            # real bars: data/SPY.csv, data/QQQ.csv, data/IWM.csv
    python run_backtest.py --synthetic            # code check only, on random data
    python run_backtest.py --data data --structure long_option --pot 2000
"""
import argparse
import json
from pathlib import Path

from engine import Config, load_bars, run_backtest, synthetic_bars


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", help="folder holding SYMBOL.csv files of 5-minute bars")
    p.add_argument("--synthetic", action="store_true", help="use random data to check the code runs")
    p.add_argument("--structure", choices=["debit_spread", "long_option"])
    p.add_argument("--pot", type=float, help="starting pot in GBP")
    p.add_argument("--risk", type=float, help="max loss per trade as a share of the pot, e.g. 0.10")
    p.add_argument("--width", type=float, help="debit spread width in USD, e.g. 1")
    p.add_argument("--out", default="results")
    a = p.parse_args()

    cfg = Config()
    if a.structure:
        cfg.structure = a.structure
    if a.pot:
        cfg.pot_gbp = a.pot
    if a.risk:
        cfg.risk_per_trade_pct = a.risk
    if a.width:
        cfg.spread_width_usd = a.width

    if a.synthetic:
        seeds = {"SPY": (680, 1), "QQQ": (610, 2), "IWM": (250, 3)}
        data = {s: synthetic_bars(300, px, seed) for s, (px, seed) in seeds.items()}
        print("SYNTHETIC DATA: this checks the code only. The figures mean nothing.\n")
    elif a.data:
        data = {s: load_bars(Path(a.data) / f"{s}.csv") for s in cfg.symbols
                if (Path(a.data) / f"{s}.csv").exists()}
        if not data:
            raise SystemExit(f"No SPY.csv, QQQ.csv or IWM.csv found in {a.data}")
    else:
        raise SystemExit("Give --data FOLDER or --synthetic")

    trades, summary = run_backtest(data, cfg)
    out = Path(a.out)
    out.mkdir(exist_ok=True)
    trades.to_csv(out / "trades.csv", index=False)
    (out / "summary.json").write_text(json.dumps(summary, indent=2, default=str))

    print(f"Structure: {cfg.structure} | pot GBP {cfg.pot_gbp:.0f} (USD {cfg.pot_usd:.0f})")
    if summary["trades"] == 0:
        print("No trades taken. Skipped:", summary["skipped"])
        return
    for k in ("trades", "win_rate", "avg_win_usd", "avg_loss_usd", "profit_factor",
              "gross_usd", "total_costs_usd", "net_usd", "return_pct", "max_drawdown"):
        print(f"  {k:16} {summary[k]}")
    print("  skipped         ", summary["skipped"])
    print("  in sample       ", summary["in_sample"])
    print("  out of sample   ", summary["out_of_sample"])
    for sym, st in summary["by_symbol"].items():
        print(f"  {sym:16} {st}")
    print(f"\nGATE: {summary['gate']}", "" if not summary["gate_reasons"] else summary["gate_reasons"])
    print(f"Trade log and summary saved in {out}/")


if __name__ == "__main__":
    main()
