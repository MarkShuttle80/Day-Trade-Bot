# Day-Trade-Bot

Automated day trading test for SPY, QQQ and IWM same-day calls and puts.
**Paper trading only. No real money can be traded from this repo.**

## Dashboard

The Money Elves (the workshop page): https://markshuttle80.github.io/Day-Trade-Bot/ (GitHub Pages, served from `docs/`).

## How it works

- **Signal:** opening range breakout (first 15 minutes), confirmed by VWAP. An up-break buys a call, a down-break buys a put.
- **Exit:** stop at the middle of the opening range, target at twice the risk, or 15:15 New York time.
- **Risk:** notional pot of GBP 3,000, 5% at risk per trade, one position at a time, trading stops for the day after a 10% loss.
- **Strike:** at the money, or up to three strikes out if that is what fits the risk budget.

## What runs where

| Part | Where | When |
|---|---|---|
| `paper_bot.py` | GitHub Actions, "Paper bot" | Every US trading day, from just before the open |
| `run_backtest.py` | GitHub Actions, "Backtest" | On demand |
| Orders and prices | Alpaca paper account | |
| Results | `logs/` and `results/` in this repo, copied to Supabase | |

## Set-up (once)

1. Create a paper-only account at alpaca.markets and generate paper API keys.
2. In this repo: Settings > Secrets and variables > Actions > New repository secret. Add
   `ALPACA_API_KEY`, `ALPACA_SECRET_KEY` and `SUPABASE_KEY`.
3. Actions > Backtest > Run workflow.

## Controls

- **Pause:** add an empty file called `STOP` to the repo. Delete it to resume.
- **Safety net:** after every session the workflow closes any option position still open.

## Gates

- **Backtest to paper:** 100 or more trades, net profit after costs, profit factor of 1.3 or more,
  drawdown no worse than 25%, and a profitable held-back period.
- **Paper to live:** 60 or more trading days, net profit after costs, in line with the backtest.

## Limits

1. Backtest option prices are modelled, not historical quotes.
2. Paper fills use Alpaca's free indicative option quotes. Real fills will be worse.
3. The bot reads free IEX prices live and full-market prices in the backtest. They differ slightly.
4. Alpaca paper charges no commission. The logs deduct USD 0.65 a contract (USD 1.00 minimum) each way,
   to match Interactive Brokers, the intended live broker.
5. The noise band bot was tested with an exit at the 16:00 close and with full-market prices. Live, it exits at 15:50 and reads free IEX prices for the current day.
6. GitHub can start scheduled jobs late. Acceptable for a test, not for real money.

Research software, not financial advice.
