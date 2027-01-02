# Research and learning rules

These rules bind every bot and every person changing this repo.

1. **Paper only.** Nothing here may trade real money. Going live is a separate decision for Mark.
2. **The master bot's limits are not edited by the research or learning bots.** That covers
   `bots/registry.json` risk limits, `master.py`, the daily loss limit and the 5% risk per trade.
3. **Every idea needs an economic reason** written down before it is tested: who is on the other
   side of the trade and why they keep paying.
4. **Data split.** 60% develop, 20% validate, 20% lock-box. The lock-box is opened once, for a
   system that has already passed on develop and validate. A system that fails the lock-box is retired.
5. **Every attempt is logged** in `research/log.md`, pass or fail, with its variants declared before it
   runs. During the testing phase there is no cap on the number of new ideas (Mark's decision,
   30 December 2026; the earlier limit was three a week). The protection against lucky passes is rule 12
   and the single lock-box opening, not the pace. The cap is reviewed before any pilot.
6. **Promotion to paper** needs: positive after costs in develop and validate, a t-statistic above 2
   in develop, at least 100 trades, and a lock-box pass. Otherwise the status stays `research`.
7. **A paper bot's rules are frozen while it trades.** The learning bot may propose a change, test it
   as a new version through rules 3 to 6, and switch versions only on a pass. No tuning on paper results
   from fewer than 40 trades.
8. **Promotion to live** needs 60 or more paper trading days, net profit after costs in line with the
   back-test, and Mark's written decision.
9. **Forward tests.** An idea that needs real option quotes may trade on paper without a back-test pass,
   because modelled prices would decide the answer. At most three forward tests run at once. Each is
   declared in advance with its reason, counts as one research attempt, and has a capped loss per trade.
10. **New markets and new bots** are allowed when rule 3 is met and the instrument trades on the Alpaca
    paper account with tight spreads. Each new market starts at status `research`.
11. **Checkpoints for paper bots.** Early read at 20 sessions: a bot that has lost more than 10% of its
    pot, or traded on fewer than 30% of sessions, is retired and its slot freed for the next idea. Full
    gate at 60 sessions. A real-money pilot is not considered until a bot is profitable on paper, and
    then only on Mark's decision.
12. **A higher bar after 100 attempts.** The more ideas are tried, the more will pass by luck. From attempt
    101, a candidate needs a t-statistic above 2.5 in develop, a positive validate period, and then a
    lock-box that is positive with a combined t-statistic above 3 across all three periods.
13. **Departments.** Each trading bot belongs to one department with its own pots, so one department's
    losses cannot be hidden by another's gains. Results are reported per department.
14. **Trials.** A near miss may trade on paper as a trial, clearly labelled. It is not a pass. Its paper
    sessions are its fresh test: early read at 20 sessions, full gate at 60, and no real money unless it
    then meets rule 12 on data it has not seen.
    During the testing phase there is no cap on the number of trials running at once (Mark's decision,
    31 December 2026; the registry limit was three). Every other limit stays: paper money only, the risk
    per trade, the daily loss limit and the pot drawdown stop. The cap is reviewed before any pilot.
15. **Capital plan (Mark's decision, 30 December 2026).** Paper pots stay at GBP 3,000 a bot and the risk
    limits stay as they are. If a strategy earns a real-money pilot: start at GBP 3,000, then up to
    GBP 10,000 for a period, then up to GBP 50,000 plus profits if it keeps working. Each step is
    Mark's decision.
16. **The Options desk stays open.** Its current strategies failed their tests and run only as five-session
    order-code tests. The desk keeps its pots and takes on a new strategy when one passes.
17. **Luck check before any pilot** (Mark's request, 30 December 2026). Every bot that came out of research
    is put through `luck_check.py`: selection against the number of attempts, the unseen year alone, a
    coin-toss placebo market, nearby settings, spread across years, and a bootstrap range. A bot needs
    "Luck unlikely" (five of six, placebo included) before real money. It is a diagnostic on the result we
    have: it reads the already-opened lock-box, never one that is still shut, and nothing it shows may be
    used to change a bot's rules. Re-run it monthly as the unseen period grows.
    **Older years** (Mark's decision, 31 December 2026). Before real money, a bot's rule is also run unchanged on
    January 2016 to December 2021 (`older_years.py`) and should hold up: positive after costs, t above 1.65.
    Markets change, so this check never blocks research, a lock-box opening or paper trading. A rule that fails
    it, or that cannot be run on those years because its market or its reason is new, can still reach a pilot by
    a longer route: 120 paper sessions instead of 60, in profit after costs, with every other rule met.
18. **No elf is replaced by a worse one** (Mark's request, 1 January 2027).
    (a) A running version stays frozen (rule 7). A new version runs beside it, on paper or as a shadow with no orders,
    and replaces it only if it clears rule 12 and earns more than the old one after costs on the same days, in
    develop, in validate and over at least 60 paper sessions. Otherwise the old version stays and nothing is lost.
    (b) `elf_watch.py` checks every share elf weekly for a fading edge. "Weaker" means look for the cause. "Faded"
    means no real money and no larger pot. "Faded" at two monthly readings in a row means the research bot
    recommends retirement and Mark decides.
    (c) No filter is added to an elf because it would have avoided past losses. It is a new idea and is tested as one.
19. **Fast track to a first pilot** (Mark's decision, 1 January 2027). Paper trading cannot prove an edge in 30 or in
    60 sessions; the back-test, the unseen year, the luck check and the older years do that. Paper trading proves the
    machinery. So an elf may be put to Mark for a first pilot of GBP 3,000 after 30 paper sessions, not 60, if all
    of these hold:
    (a) it has passed rule 12, the luck check and the older-years check in rule 17 (an elf on the 120-session route
        is not eligible);
    (b) every paper trade matches what its back-test rule would have done on that day;
    (c) its fills cost no more than 2 basis points a round trip, measured over at least 40 fills;
    (d) its last 15 sessions in a row have a clean audit;
    (e) it is not down more than 5% of its pot.
    The step up to GBP 10,000 still waits for 60 sessions and rule 8. The elf is chosen on its test evidence, never
    because it happened to do best on paper. Going live remains Mark's written decision alone.
20. **Holding overnight** (Mark's decision, 1 January 2027). Research may test rules that hold for days. A rule that has
    passed rule 12 as a multi-day rule may run as a paper elf and keep its shares between sessions, on these terms:
    (a) paper only, shares only, buying only, never more than its own pot and never borrowed;
    (b) the session's close-out step closes everything in the account EXCEPT the shares this elf's state file records,
        and the audit checks that what is left open matches that record exactly. Any difference is a failed audit;
    (c) every other elf stays a day elf and is closed out as before;
    (d) rule 11's "trades on 30% of sessions" test does not apply to it; it is read at 20 closed trades instead;
    (e) a position held overnight can open well past any stop. Its worst ten-year trade and worst night are shown on
        its card, and it is sized on that figure, not on its average;
    (f) no pilot with real money holds overnight without a separate written decision from Mark.
21. **The master's floor watch and the desk stop** (Mark's decisions, 2 January 2027). While a session runs, `floor_watch.py`
    checks every five minutes that the account holds exactly what the elves' own records add up to, and alerts when a
    difference stands for two checks. It may halt NEW trades for the rest of the day, and nothing else, when:
    (a) all elves together are down more than 2% of the money at work that day (the pots of the elves the master cleared), or
    (b) a difference between the account and the records has stood for three checks running (15 minutes).
    Every elf reads the halt before it opens a trade. Trades already open are never touched by the halt: they run on and
    close by their own rules. The halt carries its date and does not carry over. The 2% and the three checks are risk
    limits and change only on Mark's decision. Going below them (more cautious) also needs his decision.
