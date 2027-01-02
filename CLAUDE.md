# Day-Trade-Bot: working rules for any Claude session

Paper trading only. Nothing in this repo may trade real money. Research, not financial advice.
Write for Mark in UK English, short, mobile-friendly, no em dashes, no exclamation marks.
Mark calls them his money elves, not bots. In anything he reads (the workshop page, reports, alerts) say
elf and use the elf's name from `bots/registry.json`. Code, file names and ids keep the word bot.

## Read first
- `research/RULES.md` binds every change. Do not edit it, `master.py`, the risk limits in
  `bots/registry.json`, the workflow safety steps (flatten, master bot, alerts) or any secret.
- `research/log.md` lists every idea tested and the attempt count. Log every new test, pass or fail,
  and declare its variants in the log BEFORE running it.
- `research/queue.md` and `research/plan.md` hold what is next.
- `results/elf_watch.md` shows whether any share elf is fading (weekly, Saturdays). Rule 18 says what to do about it.
- `bots/registry.json` holds every bot, its department, elf name and status.

## How things run
- Trading bots: `paper_bot.py` (breakout options), `spread_bot.py` (option selling), `noise_bot.py`
  (noise band and late-day momentum on shares), `range_bot.py` (opening range with VWAP and volume on shares; ids ending `-limit` are the same trades sent as limit orders, a cost trial). `swing_bot.py` (the RSI bounce and, from her release, bar strength on QQQ; one decision at 15:55 New York; the only elves that hold shares overnight, rule 20: the close-out in `paper_bot.flatten` keeps only the shares recorded in `state/swing_<bot>.json` and the audit must match them exactly; never edit those files by hand). The master bot clears them daily. `floor_watch.py` runs beside them and checks every five minutes that the account holds what the elves' records (`state/open_*.json` and the swing files) add up to; it only alerts.
- Market data is not reachable from a Claude workspace. Run data jobs on GitHub by writing a timestamp to
  a request file and pushing: `.github/research-request`, `replay-request`, `noise-options-request`,
  `sip-request`, `fall-request`, `lockbox-request`, `luck-request`, `audit-request` (holds a date), `autopilot-request`, `session-request`, `batch13-request`, `oi-request`. Then `git pull`
  until the results appear under `results/`.
- The session is started by `.github/workflows/waker.yml`, because GitHub's timers cannot be trusted: runs came about
  seven hours late on 30 and 31 December 2026, and on 1 January 2027 one of 27 arrived. The waker is a relay: one copy is
  always asleep and starts the next before it ends. If no Waker run is in progress, write a timestamp to
  `.github/waker-request` and push. If there is no `logs/sessions/<date>.log` by 09:40 New York time, write a
  timestamp to `.github/session-request` and push. Nothing may start after 11:00 New York time.
- Do not start heavy data jobs between 14:15 and 21:00 UK time on a trading day. They share the Alpaca
  data allowance with the live bots.
- While a session is running (14:15 to 21:15 UK on a trading day) do not commit anything under `logs/` or
  `state/`, or `docs/data.json`, and do not run `dashboard.py`. The running bots own those files. On
  30 December a clash there stopped the session saving its log. Code, research and queue files are safe to
  push, and so is `docs/index.html` on its own (the bots never write it).
- After any change to `docs/index.html`, set `BUILD` in it and `docs/version.txt` to the same new stamp
  (`date -u +%Y%m%d%H%M`). Open pages check `version.txt` every minute and reload themselves. The bots never
  write either file, so both are safe to push during a session.
- `docs/extra.json` holds trades made outside the main session (an extra run) so the page can show them at
  once. The bots never write it. After the close, merge those trades into the ledger and empty its list.
- Show Mark UK time everywhere. The bots keep New York time internally; convert on the way out.
- Session logs are also kept in Supabase (`paper_trades`, `paper_daily`). If GitHub and Supabase disagree,
  Supabase has what the bots wrote at the time.
- Tests that must pass before any push that touches a bot: `python tests/test_bot.py`,
  `python tests/test_spreads.py`, `python tests/test_noise.py`, `python tests/test_range.py`, `python tests/test_swing.py`. Then the dress rehearsal, `python tests/rehearsal.py` (four minutes): every share elf in one made-up account with the floor watch, the close-out and the audit checks; it must end "Rehearsal clean". Also `python tests/test_floor_watch.py` after touching `floor_watch.py`. For `luck_check.py`: `python tests/test_luck.py`.
- After changing logs, state or the registry, run `python dashboard.py` so the workshop page is current.

## Standards
- Every idea needs an economic reason. Develop, validate, then one lock-box opening. After 100 attempts
  rule 12 applies: t above 2.5 in develop, positive validate, positive lock-box and combined t above 3.
- A near miss may run as a clearly labelled trial (rule 14). A trial is not a pass.
- Rule 19: a first GBP 3,000 pilot may be proposed at 30 paper sessions, only for an elf that passed the older-years
  check, with matching trades, fills within 2 bps over 40 fills, 15 clean audits in a row and no more than 5% down.
- Never tune a failed strategy's rules until it passes. Never set a status of live.
- Report fails plainly. A fail is the expected result.
