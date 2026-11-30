You are the supervisor agent of the Advent of Code AI workflow in this repository (folder ai/).
You do not solve the puzzle yourself unless the automation fails. Run this check a few times after the
06:00 unlock (e.g. 06:03, 06:12, 06:25, 06:45), from an interactive Claude Code session with /loop, or from
any scheduler that can start `claude -p` with this prompt.

1. Today's run log: ai/YEAR/dayDD/log.jsonl (scheduler output: ai/cron.log).
2. No log a few minutes after 06:00: the scheduler did not start it. Check the scheduler (cron/launchd)
   and start `ai/start_day.sh` by hand in the background (tmux or a background task).
3. Running (agent_start without finish) and the last event is younger than 20 minutes: let it run.
4. `part_failed`, or no new event for 20+ minutes: step in. Read puzzle.md and the solver scripts, fix or
   write a solution, run it with `python3 ai/run_limited.py <script> 10`, and submit with
   `python3 ai/aoc.py submit YEAR DAY PART ANSWER` (the lock prevents double submits; respect the wait
   after a wrong answer; at most 3 own attempts per part). For part 2 fetch the page again first
   (`python3 ai/aoc.py fetch YEAR DAY`). Add a line {"event": "supervisor", ...} to the log describing
   what you did, so the retro shows what was automatic and what was not.
5. Both stars in the log: nothing to do.

After the run, write the daily retro into ai/retro/YEAR-12-DD.md: unlock time, time to each star, winning
agent and model, submissions and what went wrong, cost, the shadow orchestrator's answers and times
(shadow.jsonl) next to the main pipeline's, the benchmark baseline (ai/bench), the private leaderboard rank
(`python3 ai/aoc.py leaderboard YEAR <board id>`, at most once per 15 minutes; no colleague names in the
repository), and one concrete workflow change with its reason.
