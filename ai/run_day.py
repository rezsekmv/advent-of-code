"""Solve one Advent of Code day with two independent Claude Code agents.

Flow per part:
  1. Fetch puzzle + input (waits for the 06:00 Budapest unlock).
  2. Two headless `claude -p` agents run in parallel, each writes its own solver script
     (agent A: the most direct correct solution, agent B: a solution built to be fast).
  3. The orchestrator runs every finished script itself with a hard timeout (default 10 s)
     and takes the answer from that run, not from the agent's claim.
  4. The first answer that finishes in time is submitted; if it is wrong, the other agent's
     different answer is tried, then one feedback round (too high / too low) is run.
  5. Every step goes to <year>/dayDD/log.jsonl (timestamps, model, attempts, runtimes).

Usage:
  AOC_SESSION=... python3 run_day.py --year 2026 --day 1
  python3 run_day.py --year 2025 --day 3 --dry-run     # compare with already-accepted answers, no submit
"""
import argparse
import concurrent.futures as cf
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import threading
import time

import aoc

HERE = os.path.dirname(os.path.abspath(__file__))
# Plain Claude Code from PATH with the user's own login; override with CLAUDE_BIN if needed.
CLAUDE = os.environ.get("CLAUDE_BIN") or shutil.which("claude") or "claude"

STYLES = {
    "a": "Write the most direct correct solution. Correctness first, keep it simple.",
    "b": ("Write a solution designed to be fast on the full input: think about the input size "
          "and pick an efficient algorithm (memoization, math, graph search, cycle detection, "
          "interval arithmetic) instead of brute force when brute force would be slow."),
}
# One or two agents, "model[:effort]" each. Default: a single sonnet:low agent (fastest in the
# 2025 benchmark). For a race of two: AOC_AGENTS="sonnet:low,haiku:low".
_specs = os.environ.get("AOC_AGENTS", "sonnet:low").split(",")
AGENTS = {name: (spec.strip(), STYLES[name]) for name, spec in zip("ab", _specs)}

PROMPT = """You are solving Advent of Code {year} day {day}, part {part}, as fast as possible.
Files in the current directory: puzzle.md (the puzzle text{p2note}), input.txt (my real input).
{style}

Rules:
- Write ONE Python 3 script named {script} that reads input.txt and prints ONLY the part {part} answer
  on the last line. Standard library only. It must finish in under {timeout} seconds.
- Decide yourself whether a test is worth it: if the example in the puzzle is clear and its expected
  result is stated, run your logic on the example once. If the example is ambiguous or you cannot make
  the example match after one or two tries, do NOT get stuck on it: run on input.txt and move on.
- Run the script once on input.txt with python3 to make sure it finishes and prints a plausible answer.
- Do not read or write any file outside this directory. Do not submit anything; I submit.
{feedback}
When done, reply with exactly one line: ANSWER: <the value your script printed>"""


def now():
    return dt.datetime.now().isoformat(timespec="seconds")


class Day:
    def __init__(self, year, day, timeout, dry_run, agent_minutes):
        self.year, self.day = year, day
        self.timeout, self.dry_run = timeout, dry_run
        self.agent_seconds = agent_minutes * 60
        self.dir = aoc.day_dir(year, day)
        self.log_path = os.path.join(self.dir, "log.jsonl")
        self.known_answers = []

    def log(self, event, **kw):
        rec = {"t": now(), "event": event, **kw}
        with open(self.log_path, "a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(json.dumps(rec, ensure_ascii=False), flush=True)

    def child_env(self):
        # The agents never need the AoC session cookie.
        return {k: v for k, v in os.environ.items() if k != "AOC_SESSION"}

    def run_agent(self, name, part, feedback=""):
        spec, style = AGENTS[name]
        model, _, effort = spec.partition(":")
        script = f"solve_{name}_p{part}.py"
        prompt = PROMPT.format(
            year=self.year, day=self.day, part=part, style=style, script=script, timeout=self.timeout,
            p2note=", now including part 2; your part 1 script may be reused" if part == 2 else "",
            feedback=feedback)
        cmd = [CLAUDE, "-p", prompt, "--model", model,
               "--allowedTools", "Read,Write,Edit,Bash(python3:*),Bash(ls:*),Bash(head:*),Bash(wc:*)",
               "--output-format", "json"]
        if effort:
            cmd += ["--effort", effort]
        model = spec
        t0 = time.time()
        self.log("agent_start", agent=name, model=model, part=part, feedback=bool(feedback))
        proc = subprocess.Popen(cmd, cwd=self.dir, env=self.child_env(), stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, stdin=subprocess.DEVNULL, text=True)
        self.procs[name] = proc
        try:
            stdout, stderr = proc.communicate(timeout=self.agent_seconds)
            out = subprocess.CompletedProcess(cmd, proc.returncode, stdout, stderr)
            if self.solved.is_set():
                return name, None  # the other agent already won; nothing to do
            meta = {}
            try:
                j = json.loads(out.stdout)
                meta = {"cost_usd": j.get("total_cost_usd"), "turns": j.get("num_turns"),
                        "claimed": (j.get("result") or "").strip()[-120:]}
            except ValueError:
                meta = {"stdout_tail": out.stdout[-300:], "stderr_tail": out.stderr[-300:]}
            self.log("agent_done", agent=name, part=part, seconds=round(time.time() - t0, 1),
                     rc=out.returncode, **meta)
        except subprocess.TimeoutExpired:
            proc.kill()
            self.log("agent_timeout", agent=name, part=part, seconds=self.agent_seconds)
        return name, script

    def stop_agents(self):
        self.solved.set()
        for name, proc in self.procs.items():
            if proc.poll() is None:
                proc.kill()
                self.log("agent_stopped", agent=name, reason="other agent already solved it")

    def run_script(self, script):
        path = os.path.join(self.dir, script)
        if not os.path.exists(path):
            return None, None, "missing"
        t0 = time.time()
        try:
            out = subprocess.run([sys.executable, script], cwd=self.dir, capture_output=True, text=True,
                                 timeout=self.timeout)
        except subprocess.TimeoutExpired:
            return None, self.timeout, "timeout"
        secs = round(time.time() - t0, 2)
        lines = [ln.strip() for ln in out.stdout.splitlines() if ln.strip()]
        if out.returncode != 0 or not lines:
            return None, secs, f"error rc={out.returncode}: {out.stderr.strip()[-200:]}"
        return lines[-1], secs, "ok"

    def check(self, part, answer):
        if self.dry_run:
            if len(self.known_answers) >= part:
                ok = str(answer) == self.known_answers[part - 1]
                return ("right" if ok else "wrong"), 0, f"dry-run, accepted answer {self.known_answers[part - 1]}"
            return "unknown", 0, "dry-run without a known answer"
        while True:
            verdict, wait, msg = aoc.submit(self.year, self.day, part, answer)
            if verdict != "wait":
                return verdict, wait, msg
            self.log("submit_wait", part=part, seconds=wait)
            time.sleep(wait + 1)

    def solve_part(self, part, rounds=2):
        tried = {}
        feedback = ""
        for rnd in range(rounds):
            self.procs, self.solved = {}, threading.Event()
            with cf.ThreadPoolExecutor(max_workers=2) as pool:
                futures = [pool.submit(self.run_agent, n, part, feedback) for n in AGENTS]
                for fut in cf.as_completed(futures):
                    name, script = fut.result()
                    if script is None:
                        continue
                    answer, secs, status = self.run_script(script)
                    self.log("script_run", agent=name, part=part, status=status, seconds=secs, answer=answer)
                    if status != "ok" or answer in tried:
                        continue
                    if self.dry_run is False and time.time() < getattr(self, "next_submit", 0):
                        time.sleep(max(0, self.next_submit - time.time()))
                    verdict, wait, msg = self.check(part, answer)
                    tried[answer] = verdict
                    self.log("submit", agent=name, part=part, answer=answer, verdict=verdict,
                             msg=msg.strip()[:300])
                    if verdict in ("right", "done"):
                        self.stop_agents()
                        return answer
                    self.next_submit = time.time() + wait
            hints = ", ".join(f"{a} was {v}" for a, v in tried.items())
            feedback = (f"\nPrevious answers were rejected by Advent of Code: {hints}. "
                        "Re-read the puzzle carefully (edge cases, off-by-one, overflow, "
                        "what exactly is asked) and fix the script.")
        self.log("part_failed", part=part, tried=tried)
        return None

    def run(self):
        start = time.time()
        self.log("start", year=self.year, day=self.day, dry_run=self.dry_run, timeout=self.timeout)
        _, self.known_answers = aoc.fetch(self.year, self.day)
        self.log("fetched", seconds=round(time.time() - start, 1))
        results = {}
        for part in (1, 2):
            if part == 2:
                _, self.known_answers = aoc.fetch(self.year, self.day)  # part 2 text appears after part 1
                with open(os.path.join(self.dir, "puzzle.md")) as f:
                    if "Part Two" not in f.read():
                        self.log("no_part_two")  # the last day has a single puzzle
                        break
            ans = self.solve_part(part)
            results[part] = ans
            self.log("part_result", part=part, answer=ans, elapsed=round(time.time() - start, 1))
            if ans is None:
                break
        self.log("finish", results=results, total_seconds=round(time.time() - start, 1))
        return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, default=dt.date.today().year)
    ap.add_argument("--day", type=int, default=dt.date.today().day)
    ap.add_argument("--timeout", type=int, default=10, help="seconds a solver script may run")
    ap.add_argument("--agent-minutes", type=int, default=20, help="time cap for one agent run")
    ap.add_argument("--dry-run", action="store_true", help="never submit; compare with accepted answers")
    a = ap.parse_args()
    Day(a.year, a.day, a.timeout, a.dry_run, a.agent_minutes).run()


if __name__ == "__main__":
    main()
