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
   (with the reason).
9. **Supervisor agent**: a Claude Code agent prompted with `prompts/supervisor.md` watches the run
   (did the scheduler start it, is it progressing, did a part fail), steps in when needed, logs what it
   did, and writes the retro. The automation itself does not depend on it.
10. **Shadow orchestrator** (optional, `AOC_SHADOW=1`): `shadow_day.sh` starts a Claude Code
    orchestrator (`prompts/shadow_orchestrator.md`) that solves the same puzzle with two subagents but
    never submits; it records its answers and times in `shadow.jsonl`, so the script-orchestrated and the
    agent-orchestrated architecture can be compared on the same puzzle.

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

- **v17 (2026-12-13)**: `start_day.sh` skips a day after the event's last day (12 since 2025, 25 before;
  `AOC_LAST_DAY` overrides) and logs a `skip` line. On 2026 day 13 the run warmed three agents, waited
  10 minutes for a page that never unlocked, and ended on an HTTP 403.
- **v16 (2026-12-12)**: `aoc.submit` treats the "You've finished every puzzle" reply as `right`. On the final
  day part 2 is a free star with no puzzle answer; on 2026 day 12 the first part 2 submit (+39.5 s) got the
  star, but the reply was parsed as `unknown`, so the run kept going for 3.5 minutes, spent about $1.80 on
  feedback rounds and three more submits, and logged `part_failed` although both stars were in.
- **v15 (2026-12-10)**: each agent's script now runs in that agent's own worker thread, right after its
  answer arrives; only the submit stays in the main loop. Before, scripts ran one after another, so on day 10
  the second agent's script waited 8.3 s behind the first one's 10 s timeout. A winning answer also kills any
  script still running. Offline stub test: a correct script behind a hanging one is submitted after 0.7 s
  (before: 10.4 s). Offline bench on 2026 days 7, 9 and 10 (2 reps each, live trio): 12/12 parts right, no
  leftover processes; the timing differences between the old and new loop were within model noise.
- **v13 (2026-12-07)**: up to `AOC_CRASH_ROUNDS` (default 2) extra feedback rounds while no answer has been
  rejected. A crashed script submits nothing, so retrying is free until a wrong answer brings a lockout.
  Why: an offline benchmark of the live pipeline on 2026 days 1-7 (accepted answers stubbed in, nothing sent
  to Advent of Code) showed day 7 part 2 failing for every single agent: sonnet:low 0/3, sonnet:medium 1/3,
  opus:low 0/3. A fresh rescue session (opus or sonnet:medium) and an input-profile hint did not help (0/3
  each); more attempts did: with the extra rounds sonnet:low solved it 4 times in 6 (23-35 s). Racing two
  agents solved it every time (sonnet:low + opus:low 5/5, two sonnet:low 6/6), but that is a separate
  decision (`AOC_AGENTS`). Days 1-6 are unchanged: the extra rounds only start after a failure.

- **v12 (2026-12-07)**: the feedback round now gets the script errors of the previous round (the last two
  tracebacks) next to any rejected answers, and a hint to check how the real input differs from the example.
  Why: on day 7 part 2 both scripts crashed, `tried` stayed empty, and the retry message was "Previous answers
  were rejected by Advent of Code: ." with no traceback, so the retry was blind and the part failed. Checked
  with a stubbed unit test and a dry run on 2025 day 3.

- **v11 (2026-12-06)**: the warm session logs `think_s` (first thinking event) and `text_s` (first text
  event), in seconds after the message was sent, on the `agent_done` line. Thinking time is
  `text_s - think_s`; a missing `think_s` means no thinking block. Observation only, the early return is
  unchanged. Why: part 1 model time grew three days running (2.6, 3.0, 3.9 s) and day 6 part 2 took 10.2 s,
  with no way to tell thinking from writing. Dry run 2025 day 3: both stars right.

- **v10 (2026-12-03)**: `AOC_TERSE=1` (opt-in, needs `AOC_PROMPT=notools`): the system prompt and every
  message ask for a reply that starts with the ```python fence, with no prose. Why: day 3's slow call
  (4.8 s) was the model thinking before writing, which no CLI switch turns off (tried `MAX_THINKING_TOKENS=0`,
  `CLAUDE_CODE_DISABLE_THINKING=1`, `CLAUDE_CODE_DISABLE_ADAPTIVE_THINKING=1`, `alwaysThinkingEnabled:false`,
  `--thinking disabled`), so the only lever left is the text written around the code. Speed probe on 2026
  days 1-3, 3 reps, sonnet:low warm, time to fence close median part 1 / part 2: 1.29 s / 1.67 s vs
  2.03 s / 3.03 s, 0 wrong in 18 units; on day 3 alone no gain (thinking dominates). haiku (2.89 / 3.76 s,
  2 wrong on 2025) and opus were not faster. Dry run 2026 day 3 with the flag: both stars right.

- **v8 (2026-12-02)**: `start_day.sh` starts the shadow orchestrator only when `AOC_SHADOW=1`. The old
  check (`-n "$AOC_SHADOW"`) treated `AOC_SHADOW=0` as on, so on day 2 a shadow run started although it
  was meant to be off, and spent tokens next to the main pipeline. Ignoring that setting is now fixed.

- **v7 (2026-12-01)**: opt-in `AOC_WARM=1` (needs `AOC_PROMPT=notools`): one persistent
  `claude -p --input-format stream-json` process per agent, started before the fetch (a live run waits
  until 90 s before the 06:00 Budapest unlock first; an idle process survived 30, 90 and 180 s), so the
  ~1.8 s CLI start-up is paid before the puzzle opens. Part 1 is the first message, part 2 (only the new
  puzzle text) and feedback retries are further messages on the same process; a dead process or a reply
  without code falls back to the fresh notools call, then the tool agent. 2025 days 1-12, sonnet:low,
  dry-run bench, 2 reps each, serial (`bench/2025/results-warm.jsonl`, notes `bench/2025/warm-notes.md`):
  time to star median part 1 2.05 s vs 3.65 s, part 2 4.2 s vs 7.8 s, both 46/46 stars, no wrong answers,
  cost the same. Dry run 2025 day 5 end to end: 4.0 s vs 6.2 s.

- **v6 (2026-12-01)**: `AOC_PROMPT=notools` turned on for the live runs (owner: stay on Claude, faster
  on easy days). First try per part is ONE `claude -p` call with no tools, puzzle and input inline;
  run_day.py extracts the Python block and runs it. If that answer is wrong or the script fails, the
  feedback round falls back to the regular tool-using agent. 2025 bench (24 runs each): sonnet:low
  notools 46/46 stars, median 5.35 s per part vs 9.4 s with tools, about a tenth of the cost; `oneshot`
  was slower (15.65 s) and pre-warm gave no reliable gain, both stay off. Dry run 2025 day 5: both stars
  in 6.2 s end to end (2.5 s and 2.9 s per part).

- **v6 candidate (2026-12-01), not default yet**: two opt-in prompt variants, `AOC_PROMPT=oneshot` (fewer tool
  calls; slower and dearer in the benchmark, do not use) and `AOC_PROMPT=notools` (`notools.py`: one `claude -p`
  call with all tools off, puzzle and input inline, the reply is one python block that the orchestrator runs;
  optional `AOC_PREWARM=1` starts claude before the puzzle is fetched, no clear gain). 2025 days 1-12, 2 reps,
  dry-run: results in `bench/2025/results-oneshot.jsonl` (`BENCH_RESULTS`, `AOC_PROMPT=... bench.py`).

- **v5 (2026-12-01)**: one agent instead of two while the puzzles are easy (owner's call after day 1):
  default `AOC_AGENTS` is now a single `sonnet:low`, and the shadow orchestrator is off. Why sonnet and
  not haiku: in the 2025 benchmark haiku was right every time too, but slower (median 11.5 s vs 8.2 s per
  part, p90 19.2 s vs 15.2 s); it is about 10x cheaper. Day 1 2026: sonnet:low won both parts and opus was
  only ever stopped. Dry run with the single agent on 2025 day 3: both stars right, 18.1 s end to end.

- **v4 (2026-11-30)**: wrong-answer wait parsed from AoC's wording ("one minute", "5 minutes", "Xs left"),
  submits serialized with a lock and never repeated for a solved part, supervisor agent prompt, shadow
  orchestrator. Live tests on 2016 (old year): day 1 with a deliberate wrong answer first (lockout honoured,
  part 2 refetched, both stars, 62 s incl. 46 s lockout); day 2 main pipeline 7.6 s / 16.0 s to the stars,
  shadow orchestrator 22 s / 39 s, same answers.
- **v3 (2026-11-30)**: default pair `sonnet:low` (fastest median and best worst case in the
  benchmark) + `opus:medium` (steadiest of the slower ones; the stronger reasoner as a backup for
  harder, unseen puzzles). Effort level changed the times by about a second, i.e. within noise.
- **v2 (2026-11-30)**: portable: plain `claude` from PATH with the user's own login, session from
  `ai/.aoc-session` or `AOC_SESSION`, agent pair and effort set by `AOC_AGENTS`, cron / launchd /
  manual start documented, machine-specific settings only in the git-ignored `ai/local.env`.
- **v1 (2026-11-30)**: two parallel agents, 10 s run limit, first good answer submitted, one feedback
  round. Dry runs on 2025 day 1 and day 10: both stars right, about 25 s end to end each.
