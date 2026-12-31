#!/usr/bin/env bash
# Save a run's logs, state and dashboard to main, even if main moved while the run was going.
# Usage: scripts/save.sh "commit message"
# First try a rebase that keeps this run's version of any clashing line. If that cannot be done
# (for example a file was deleted on main), start from main and lay this run's files over it,
# merging the CSV logs row by row so nothing either side wrote is lost.
set -u
msg="${1:-Paper session log}"
git config user.name "day-trade-bot"
git config user.email "actions@users.noreply.github.com"
git add -A logs state bots docs
git diff --cached --quiet || git commit -q -m "$msg"
for i in 1 2 3 4; do
  git fetch -q origin main || { sleep $((i * 5)); continue; }
  if git rebase -q --autostash -X theirs origin/main 2>/dev/null; then
    git push -q origin HEAD:main && exit 0
  else
    git rebase --abort 2>/dev/null
    keep=$(mktemp -d)
    cp -r logs state docs "$keep"/
    cp bots/registry.json "$keep"/registry.json
    git reset -q --hard origin/main
    python scripts/merge_logs.py "$keep"
    git add -A logs state bots docs
    git diff --cached --quiet || git commit -q -m "$msg"
    git push -q origin HEAD:main && exit 0
  fi
  sleep $((i * 5))
done
echo "could not save the session to main after four attempts"
exit 1
