#!/bin/bash
# Daily 06:00 (Budapest) run: started by launchd at 05:58 on Dec 1-25.
# Waits for the puzzle unlock, solves it with two agents, then commits the solutions + log.
set -uo pipefail
export PATH="/opt/homebrew/bin:$HOME/.local/share/mise/shims:/usr/bin:/bin"
AI_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$AI_DIR/.." && pwd)"
YEAR="${AOC_YEAR:-$(date +%Y)}"
DAY="${AOC_DAY:-$(date +%-d)}"
cd "$AI_DIR"
AOC_SESSION=vault:AOC_SESSION bash /Users/tony/marveen/scripts/vault-env-wrapper.sh \
  /opt/homebrew/bin/python3 run_day.py --year "$YEAR" --day "$DAY" ${AOC_DRY:+--dry-run}
rc=$?
DAYDIR=$(printf "%s/day%02d" "$YEAR" "$DAY")
cd "$REPO"
[ -n "${AOC_DRY:-}" ] && exit $rc
git add "ai/$DAYDIR" 2>/dev/null
if ! git diff --cached --quiet; then
  git commit -q -m "ai: $YEAR day $DAY solutions and run log" && git push -q origin ai-2026
fi
exit $rc
