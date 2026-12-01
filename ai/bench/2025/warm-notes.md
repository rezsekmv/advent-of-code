# AOC_WARM notes (2026-12-01)

## Idle survival of a stream-json process before the first message (haiku, `--tools ''`)

| idle before first message | alive | first reply after message |
|---|---|---|
| 30 s | yes | 0.55 s |
| 90 s | yes | 0.86 s |
| 180 s | yes | 0.67 s |

No output at all is emitted while idle (no init/ready line), so readiness cannot be observed before the
first message. Decision: start the process at the beginning of run_day.py (before the fetch); on a live
run more than 90 s before the unlock, wait until unlock minus 90 s first, so the idle stays inside the
measured range (180 s).

## Benchmark (sonnet:low, notools, dry-run, 2025 days 1-12, 2 reps each, interleaved warm/cold, serial)

| | part 1 median / p90 | part 2 median / p90 (time to star from run start) | day median / p90 | stars | wrong | cost |
|---|---|---|---|---|---|---|
| AOC_WARM=1 | 2.05 s / 6.0 s | 4.2 s / 13.7 s | 4.4 s / 13.7 s | 46/46 | 0 | $1.67 |
| AOC_WARM=0 | 3.65 s / 8.6 s | 7.8 s / 13.6 s | 7.4 s / 13.6 s | 46/46 | 0 | $1.59 |

Per-day medians (p1, p2) warm vs cold: warm is faster on every day except day 9 part 1 (5.5 s vs 2.9 s,
model thinking time, not start-up) and day 10 (equal). Bench notes: the warm session is started before the
clock with a 3 s idle (stands in for the pre-unlock start); the bench now gives part 1 only the part 1 text
(live behaviour) in both modes. Warm rows carry `"warm": true`.
