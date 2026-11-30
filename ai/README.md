# AI workflow for Advent of Code 2026

Company challenge: solve every puzzle with an AI workflow, document the tools, the steps and how the
result is checked, and refine the workflow day by day. Everything lives in this `ai/` folder on the
`ai-2026` branch; the older yearly folders are left untouched.

## How a day runs

1. **05:58 (Budapest)**: a launchd job (`hu.rezsek.aoc-daily`) starts `start_day.sh`.
2. **Fetch** (`aoc.py`): polls every second until the puzzle unlocks at 06:00 (the server often lags),
   then saves the puzzle text and the input locally. Neither is committed: the AoC author asks people
   not to publish inputs.
3. **Two agents in parallel** (`run_day.py`, headless Claude Code):
   - agent **a** (Sonnet): the most direct correct solution;
   - agent **b** (Opus): a solution built to be fast on the full input.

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
8. **Retro** (about 07:00): a short note in `retro/YEAR-12-DD.md`: what worked, what did not, time to
   each star, and what changes in the workflow (with the reason).

## Running by hand

```sh
cd ai
AOC_SESSION=... python3 run_day.py --year 2026 --day 1        # real run, submits
AOC_SESSION=... python3 run_day.py --year 2025 --day 10 --dry-run  # no submit, compares with accepted answers
```

## Workflow changelog

- **v1 (2026-11-30)**: two parallel agents, 10 s run limit, first good answer submitted, one feedback
  round. Dry runs on 2025 day 1 and day 10: both stars right, about 25 s end to end each.
