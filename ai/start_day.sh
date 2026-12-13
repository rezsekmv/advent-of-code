#!/bin/bash
# Daily run: start it a minute or two before 06:00 Budapest (midnight US Eastern), e.g. from cron:
#   58 5 1-25 12 * /path/to/advent-of-code/ai/start_day.sh >> /path/to/advent-of-code/ai/cron.log 2>&1
# Waits for the puzzle unlock, solves it with two Claude Code agents, then commits and pushes
# the solutions and the run log.
#
# Needs: python3, git, and Claude Code (`claude`) logged in as the user running it.
# Optional, git-ignored: ai/local.env (sourced first; set PATH, AOC_AGENTS, AOC_SESSION or a
# wrapper command in AOC_RUNNER), and ai/.aoc-session (the session cookie).
set -uo pipefail
AI_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$AI_DIR/.." && pwd)"
[ -f "$AI_DIR/local.env" ] && . "$AI_DIR/local.env"
YEAR="${AOC_YEAR:-$(date +%Y)}"
DAY="${AOC_DAY:-$(date +%-d)}"
DAYDIR=$(printf "%s/day%02d" "$YEAR" "$DAY")
BRANCH="${AOC_BRANCH:-ai-2026}"
# Since 2025 the event has 12 days (25 before). A run after the last day only waits for a page that
# never unlocks (AoC answers 403), so skip it. AOC_LAST_DAY overrides.
LAST_DAY="${AOC_LAST_DAY:-$([ "$YEAR" -ge 2025 ] && echo 12 || echo 25)}"
if [ "$DAY" -gt "$LAST_DAY" ]; then
  echo "{\"t\": \"$(date +%Y-%m-%dT%H:%M:%S)\", \"event\": \"skip\", \"year\": $YEAR, \"day\": $DAY, \"reason\": \"after last day $LAST_DAY\"}"
  exit 0
fi

cd "$AI_DIR"
# Optional shadow orchestrator (Claude Code + two subagents, never submits) for comparison.
# Only AOC_SHADOW=1 turns it on; AOC_SHADOW=0 (or unset) keeps it off.
if [ "${AOC_SHADOW:-0}" = "1" ]; then
  AOC_YEAR="$YEAR" AOC_DAY="$DAY" nohup bash "$AI_DIR/shadow_day.sh" >/dev/null 2>&1 &
fi
${AOC_RUNNER:-} python3 run_day.py --year "$YEAR" --day "$DAY" ${AOC_DRY:+--dry-run}
rc=$?
[ -n "${AOC_DRY:-}" ] && exit $rc

cd "$REPO"
git add "ai/$DAYDIR" 2>/dev/null
if ! git diff --cached --quiet; then
  git commit -q -m "ai: $YEAR day $DAY solutions and run log" && git push -q origin "$BRANCH"
fi
exit $rc
