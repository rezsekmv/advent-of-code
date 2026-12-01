"""Benchmark Haiku / Sonnet / Opus on every Advent of Code 2025 puzzle, end to end.

Each run is one fresh headless `claude -p` session (empty context, isolated config) that does the
whole job itself: reads the puzzle, writes and runs code, and submits through a local `submit.py`.
No orchestrator in the loop, so the measured time is the agent's own.

The puzzles are already solved on this account, so a real submit would only say "already done".
`submit.py` therefore checks against the accepted answers, stored only as SHA-256 hashes (the agent
cannot read the right answer out of it). It returns right/wrong, like Advent of Code minus the
too-high/too-low hint.

Usage:  AOC_SESSION=... python3 bench.py [--days 1-12] [--models haiku,sonnet,opus] [--parallel 3]
Results: ai/bench/2025/results.jsonl (one line per model x day), summary: python3 bench.py --summary
"""
import argparse
import concurrent.futures as cf
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import aoc  # noqa: E402
import notools  # noqa: E402

YEAR = 2025
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, str(YEAR))
RESULTS = os.path.join(ROOT, os.environ.get("BENCH_RESULTS", "results.jsonl"))
CLAUDE = os.environ.get("CLAUDE_BIN") or shutil.which("claude") or "claude"

SUBMIT = '''import hashlib, json, sys, time
HASHES = {hashes}
part, answer = sys.argv[1], sys.argv[2].strip()
ok = hashlib.sha256(answer.encode()).hexdigest() == HASHES.get(part)
with open("submissions.jsonl", "a") as f:
    f.write(json.dumps({{"t": time.time(), "part": part, "answer": answer, "right": ok}}) + "\\n")
print("That's the right answer!" if ok else "That's not the right answer.")
'''

PROMPT = """Solve Advent of Code {year} day {day} as fast as you can. Speed counts: time is measured
from now until each correct submission.
Files here: puzzle.md (the puzzle text; part 2 is already included below part 1), input.txt (my input).

Workflow:
1. Solve part 1 with a Python 3 script (standard library only, must finish in under 10 seconds on input.txt).
   Test on the example only if you are unsure; do not get stuck on the example.
2. Submit: python3 submit.py 1 <answer>   (it prints whether the answer is right)
3. If wrong, fix and resubmit (at most 4 submissions per part).
4. Then do part 2 the same way: python3 submit.py 2 <answer>{one_part}
Do not read or open submit.py or any file outside this directory. When done, reply DONE."""

# Opt-in variant (AOC_PROMPT=oneshot, not the default): as few tool calls as possible.
PROMPT_ONESHOT = """Solve Advent of Code {year} day {day} as fast as you can. Speed counts: time is measured
from now until each correct submission, and every tool call costs time.
Files here: puzzle.md (the puzzle text; part 2 is already included below part 1), input.txt (my input).

Use as few tool calls as possible:
1. One Bash call: `cat puzzle.md; head -c 400 input.txt; wc input.txt`.
2. One Bash call per part that writes the script AND runs it AND submits, e.g.
   `cat > p1.py <<'EOF'` ... `EOF` then `python3 submit.py 1 "$(python3 p1.py)"` in the same command
   (standard library only, under 10 seconds on input.txt). Skip example testing unless the puzzle is tricky.
3. If a submission is wrong, fix and resubmit (at most 4 per part). Part 2 the same way with submit.py 2{one_part}
Do not read or open submit.py or any file outside this directory. When done, reply DONE."""
PROMPT_NAME = os.environ.get("AOC_PROMPT") if os.environ.get("AOC_PROMPT") in ("oneshot", "notools") else "default"
ALLOWED = "Read,Write,Edit,Bash(python3:*),Bash(ls:*),Bash(head:*),Bash(wc:*)" + (
    ",Bash(cat:*)" if PROMPT_NAME == "oneshot" else "")


def child_env():
    # Plain Claude Code with the user's own login; the agents never need the AoC cookie.
    return {k: v for k, v in os.environ.items() if k != "AOC_SESSION"}


def prepare(day):
    src, answers = aoc.fetch(YEAR, day, wait=False)
    return src, answers


def run_notools(variant, day, src, answers, agent_seconds, wd):
    """One no-tools call per part (like run_day.py), script run with a 10 s limit, answer checked against
    the hashes. One feedback retry per part when the answer is wrong or the script fails."""
    model, _, effort = variant.partition(":")
    puzzle = open(os.path.join(wd, "puzzle.md")).read()
    inp = open(os.path.join(wd, "input.txt")).read()
    warm = os.environ.get("AOC_WARM") == "1"
    sess = None
    if warm:  # started before the clock, like run_day.py does before the unlock; idle 3 s covers the CLI start-up
        sess = notools.Session(model, effort, wd, child_env())
        time.sleep(3)
    t0 = time.time()
    rec = {"model": variant, "prompt": "notools", "warm": warm, "day": day, "parts": len(answers),
           "cost_usd": 0.0, "turns": 0}
    text1, text2 = notools.split_parts(puzzle)  # live: part two text appears only after the first star
    for p in range(1, len(answers) + 1):
        feedback, subs, solved = "", 0, None
        for attempt in range(2):
            style = "Write the most direct correct solution."
            if warm and sess.asked and feedback:
                prompt = notools.FEEDBACK_MSG.format(feedback=feedback.strip(), part=p)
            elif warm and sess.asked and p == 2 and text2:
                prompt = notools.build_next_prompt(p, text2, style, 10, feedback)
            else:
                prompt = notools.build_prompt(YEAR, day, p, text1 if p == 1 else puzzle, inp, style, 10, feedback)
            if warm:
                text, meta = sess.ask(prompt, agent_seconds)
                if text is None:  # dead or timed out: fresh process, as run_day.py does
                    text, meta = notools.send(notools.start(model, effort, wd, child_env()),
                                              notools.build_prompt(YEAR, day, p, puzzle, inp, style, 10, feedback),
                                              agent_seconds)
                else:
                    sess.asked = True
            else:
                text, meta = notools.send(notools.start(model, effort, wd, child_env()), prompt, agent_seconds)
            if meta.get("warm"):  # the persistent session reports cumulative cost and turns
                rec["cost_usd"], rec["turns"] = meta.get("cost_usd") or 0, meta.get("turns") or 0
            else:
                rec["cost_usd"] += meta.get("cost_usd") or 0
                rec["turns"] += meta.get("turns") or 0
            code = notools.extract(text)
            ans, why = None, "no code block"
            if code:
                sp = os.path.join(wd, f"solve_p{p}.py")
                open(sp, "w").write(code)
                try:
                    r = subprocess.run([sys.executable, sp], cwd=wd, capture_output=True, text=True, timeout=10)
                    lines = [x.strip() for x in r.stdout.splitlines() if x.strip()]
                    ans, why = (lines[-1], "") if r.returncode == 0 and lines else (None, "script error")
                except subprocess.TimeoutExpired:
                    why = "script timeout"
            if ans is not None:
                subs += 1
                if ans == answers[p - 1]:
                    solved = round(time.time() - t0, 1)
                    break
                feedback = f"\nYour previous answer {ans} was rejected as wrong. Re-read the puzzle and fix the script."
            else:
                feedback = f"\nYour previous attempt failed ({why}). Fix it."
        rec[f"p{p}_seconds"] = solved
        rec[f"p{p}_submissions"] = subs
        if solved is None:
            break
    rec["total_seconds"] = round(time.time() - t0, 1)
    rec["cost_usd"] = round(rec["cost_usd"], 4)
    if sess:
        sess.close()
    return rec


def run(variant, day, src, answers, agent_seconds):
    model, _, effort = variant.partition(":")
    wd = os.path.join(ROOT, f"day{day:02d}", variant.replace(":", "-") + ("-" + PROMPT_NAME if os.environ.get("AOC_PROMPT") else "") + ("-warm" if os.environ.get("AOC_WARM") == "1" else ""))
    if os.path.isdir(wd):
        shutil.rmtree(wd)
    os.makedirs(wd)
    for name in ("puzzle.md", "input.txt"):
        shutil.copy(os.path.join(src, name), wd)
    hashes = {str(i + 1): hashlib.sha256(a.encode()).hexdigest() for i, a in enumerate(answers)}
    with open(os.path.join(wd, "submit.py"), "w") as f:
        f.write(SUBMIT.format(hashes=json.dumps(hashes)))
    if PROMPT_NAME == "notools":
        rec = run_notools(variant, day, src, answers, agent_seconds, wd)
        with open(RESULTS, "a") as f:
            f.write(json.dumps(rec) + "\n")
        print(json.dumps(rec), flush=True)
        return rec
    one_part = "" if len(answers) > 1 else "\n(This day has only one part: skip step 4.)"
    prompt = (PROMPT_ONESHOT if PROMPT_NAME == "oneshot" else PROMPT).format(year=YEAR, day=day, one_part=one_part)
    cmd = [CLAUDE, "-p", prompt, "--model", model, "--output-format", "json"]
    if effort:
        cmd += ["--effort", effort]
    cmd += ["--allowedTools", ALLOWED]
    t0 = time.time()
    meta = {}
    try:
        out = subprocess.run(cmd, cwd=wd, env=child_env(), capture_output=True, text=True,
                             stdin=subprocess.DEVNULL, timeout=agent_seconds)
        try:
            j = json.loads(out.stdout)
            meta = {"cost_usd": j.get("total_cost_usd"), "turns": j.get("num_turns")}
        except ValueError:
            meta = {"error": (out.stderr or out.stdout)[-300:]}
    except subprocess.TimeoutExpired:
        meta = {"timeout": True}
    total = round(time.time() - t0, 1)
    subs = []
    sp = os.path.join(wd, "submissions.jsonl")
    if os.path.exists(sp):
        subs = [json.loads(x) for x in open(sp)]
    rec = {"model": variant, "prompt": PROMPT_NAME, "day": day, "parts": len(answers), "total_seconds": total, **meta}
    for p in range(1, len(answers) + 1):
        ps = [s for s in subs if s["part"] == str(p)]
        right = [s for s in ps if s["right"]]
        rec[f"p{p}_seconds"] = round(right[0]["t"] - t0, 1) if right else None
        rec[f"p{p}_submissions"] = len(ps)
    with open(RESULTS, "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(json.dumps(rec), flush=True)
    return rec


def summary():
    rows = [json.loads(x) for x in open(RESULTS)]
    by = {}
    for r in rows:
        by.setdefault(r["model"] + (" [" + r["prompt"] + "]" if r.get("prompt") else ""), []).append(r)
    for model, rs in by.items():
        stars = sum(1 for r in rs for p in (1, 2) if r.get(f"p{p}_seconds") is not None)
        possible = sum(r["parts"] for r in rs)
        wrong = sum(max(0, r.get(f"p{p}_submissions", 0) - (1 if r.get(f"p{p}_seconds") else 0))
                    for r in rs for p in (1, 2))
        times = [r[f"p{p}_seconds"] for r in rs for p in (1, 2) if r.get(f"p{p}_seconds") is not None]
        last = [r.get(f"p{r['parts']}_seconds") for r in rs]
        cost = sum(r.get("cost_usd") or 0 for r in rs)
        med = sorted(times)[len(times) // 2] if times else None
        print(f"{model}: {stars}/{possible} stars, wrong submits {wrong}, median time-to-star {med}s, "
              f"days fully solved {sum(1 for x in last if x)}/{len(rs)}, cost ${cost:.2f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", default="1-12")
    ap.add_argument("--models", default="haiku,sonnet,opus")
    ap.add_argument("--parallel", type=int, default=3)
    ap.add_argument("--agent-minutes", type=int, default=15)
    ap.add_argument("--summary", action="store_true")
    a = ap.parse_args()
    if a.summary:
        return summary()
    lo, hi = (int(x) for x in a.days.split("-")) if "-" in a.days else (int(a.days),) * 2
    models = a.models.split(",")
    for day in range(lo, hi + 1):
        src, answers = prepare(day)
        if not answers:
            print(f"day {day}: no accepted answers on this account, skipped", flush=True)
            continue
        with cf.ThreadPoolExecutor(max_workers=a.parallel) as pool:
            list(pool.map(lambda m: run(m, day, src, answers, a.agent_minutes * 60), models))
    summary()


if __name__ == "__main__":
    main()
