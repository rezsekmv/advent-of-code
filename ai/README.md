# AI workflow for Advent of Code 2026

Company challenge: solve every puzzle with an AI workflow, document the tools, the steps and how the
result is checked, and refine the workflow day by day. Everything lives in this `ai/` folder on the
`ai-2026` branch; the older yearly folders are left untouched.

## Setup (any machine)

Needs only: Python 3 (standard library), git, and [Claude Code](https://claude.com/claude-code)
logged in as the user that runs the job.

1. Session cookie: log in on adventofcode.com, copy the `session` cookie value into `ai/.aoc-session`
   (git-ignored), or export it as `AOC_SESSION`.
2. Optional `ai/local.env` (git-ignored, sourced by `start_day.sh`): `PATH`, the agent pair
   (`AOC_AGENTS="sonnet:medium,haiku:low"`, format `model[:effort]`), or a wrapper command in `AOC_RUNNER`.
3. Schedule it a minute or two before the unlock (06:00 Budapest = midnight US Eastern):
   - **cron** (Linux, or macOS once cron has disk access):
     `58 5 1-25 12 * /path/to/advent-of-code/ai/start_day.sh >> /path/to/advent-of-code/ai/cron.log 2>&1`
   - **launchd** (macOS): copy `schedule/aoc-daily.plist.example` to `~/Library/LaunchAgents/`, fix the
     paths, `launchctl bootstrap gui/$(id -u) <plist>`.
   - **by hand / Claude Code**: `tmux new -d -s aoc ai/start_day.sh`, or start it as a background task
     from an interactive Claude Code session.
4. Dry run on an already solved day (no submit, compares with your accepted answers):
   `AOC_YEAR=2025 AOC_DAY=3 AOC_DRY=1 ai/start_day.sh`

## How a day runs

1. **05:58 (Budapest)**: the scheduler (cron or launchd) starts `start_day.sh`.
2. **Fetch** (`aoc.py`): polls every second until the puzzle unlocks at 06:00 (the server often lags),
   then saves the puzzle text and the input locally. Neither is committed: the AoC author asks people
   not to publish inputs.
3. **Two agents in parallel** (`run_day.py`, headless Claude Code):
   - agent **a** (default Sonnet): the most direct correct solution;
   - agent **b** (default Opus, set with `AOC_AGENTS`): a solution built to be fast on the full input.

   Each writes its own script (`solve_a_p1.py`, `solve_b_p1.py`, ...). Tests are the agent's call: for
   an easy puzzle it writes the code and runs it on the real input; for a harder one it checks the
   example first, but if the example will not match after one or two tries it moves on to the real
   input instead of getting stuck.
4. **Independent check**: the orchestrator runs each finished script itself with a **10 s timeout**
   and takes the answer from that run, not from what the agent claims.
5. **Submit**: the first answer that runs in time is submitted. If it is wrong, the other agent's
   different answer is tried; then one feedback round ("too high" / "too low" goes back to both
   agents). As soon as an answer is accepted the slower agent is stopped.
6. **Part 2**: the page is fetched again and the same loop runs.
7. **Log**: every step goes to `YEAR/dayDD/log.jsonl` (timestamps, model, turns, cost, runtime,
   verdicts). The solutions and the log are committed and pushed right after the run.
8. **Retro** (about 07:15): a short note in `retro/YEAR-12-DD.md` with the day's numbers next to the
   benchmark (`bench/`): what worked, what did not, time to each star, and what changes in the workflow
   (with the reason). The retro and the supervision are done by Tony (Máté's assistant); the workflow
   itself does not depend on it.

## Benchmark

`bench/bench.py` runs one fresh Claude Code session per model and day on the 2025 puzzles. The agent
does everything itself, submissions included (against a local checker holding only hashes of the
accepted answers). Results: `bench/2025/results*.jsonl`, summary: `python3 bench/bench.py --summary`.
On a machine with its own `ai/local.env`, source it first (`. ai/local.env`).

Results on 2025 (12 days, 23 stars, 3 runs in parallel, 2026-11-30). Every variant got 23/23 stars with
zero wrong submissions; "day" = time until the last star of the day:

| model:effort | median day | worst day | cost (API-equivalent) |
|---|---|---|---|
| sonnet:low | 8.4 s | 15.3 s | $1.59 |
| sonnet (default) | 8.6 s | 33.9 s | $1.61 |
| sonnet:medium | 8.8 s | 21.6 s | $1.62 |
| opus:low | 10.4 s | 36.4 s | $3.28 |
| opus (default) | 10.9 s | 26.2 s | $3.26 |
| opus:medium | 11.2 s | 16.8 s | $3.23 |
| haiku (default) | 11.9 s | 31.1 s | $0.13 |
| haiku:low | 12.3 s | 30.7 s | $0.14 |
| haiku:medium | 14.2 s | 22.8 s | $0.14 |

Caveats: the 2025 puzzles are very likely in the models' training data, and the part 2 text was
visible from the start (live, it opens only after the first star). One run per variant, so a second or
two of difference is noise.

## Running by hand

```sh
cd ai
AOC_SESSION=... python3 run_day.py --year 2026 --day 1        # real run, submits
AOC_SESSION=... python3 run_day.py --year 2025 --day 10 --dry-run  # no submit, compares with accepted answers
```

## Workflow changelog

- **v3 (2026-11-30)**: default pair `sonnet:low` (fastest median and best worst case in the
  benchmark) + `opus:medium` (steadiest of the slower ones; the stronger reasoner as a backup for
  harder, unseen puzzles). Effort level changed the times by about a second, i.e. within noise.
- **v2 (2026-11-30)**: portable: plain `claude` from PATH with the user's own login, session from
  `ai/.aoc-session` or `AOC_SESSION`, agent pair and effort set by `AOC_AGENTS`, cron / launchd /
  manual start documented, machine-specific settings only in the git-ignored `ai/local.env`.
- **v1 (2026-11-30)**: two parallel agents, 10 s run limit, first good answer submitted, one feedback
  round. Dry runs on 2025 day 1 and day 10: both stars right, about 25 s end to end each.
