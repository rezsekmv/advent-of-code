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
import tempfile
import threading
import time

import aoc
import notools

HERE = os.path.dirname(os.path.abspath(__file__))
# Plain Claude Code from PATH with the user's own login; override with CLAUDE_BIN if needed.
CLAUDE = os.environ.get("CLAUDE_BIN") or shutil.which("claude") or "claude"

STYLES = {
    "a": "Write the most direct correct solution. Correctness first, keep it simple.",
    "b": ("Write a solution designed to be fast on the full input: think about the input size "
          "and pick an efficient algorithm (memoization, math, graph search, cycle detection, "
          "interval arithmetic) instead of brute force when brute force would be slow."),
    "c": ("Before writing code, look at the structure of the real input (sizes, repeated names, "
          "cycles, several definitions of the same thing) and pick a method that is exact for ALL of it, "
          "e.g. solving the whole rule set at once (a system of equations) instead of step by step."),
}
# One to three agents, "model[:effort]" each. Default: a single sonnet:low agent (fastest in the
# 2025 benchmark). For a race of two: AOC_AGENTS="sonnet:low,haiku:low"; a third agent gets the
# structure-first style "c" (e.g. a slower, higher-effort safety net).
_specs = os.environ.get("AOC_AGENTS", "sonnet:low").split(",")
# v13: up to AOC_CRASH_ROUNDS extra feedback rounds while no answer was rejected. A crashed script
# costs nothing at AoC (nothing is submitted), so retrying is free until a wrong answer brings a lockout.
# Offline bench, 2026 day 7 part 2, sonnet:low: 0/3 with the old 2 rounds, 2/3 with 2 extra rounds.
CRASH_ROUNDS = int(os.environ.get("AOC_CRASH_ROUNDS", "2"))
AGENTS = {name: (spec.strip(), STYLES[name]) for name, spec in zip("abc", _specs)}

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

# Opt-in variant (AOC_PROMPT=oneshot, not the default): as few tool calls as possible.
PROMPT_ONESHOT = """You are solving Advent of Code {year} day {day}, part {part}. Speed is everything: every tool call costs time.
Files in the current directory: puzzle.md (the puzzle text{p2note}), input.txt (my real input).
{style}

Do it in as few tool calls as possible (target: 2):
1. One Bash call: `cat puzzle.md; head -c 400 input.txt; wc input.txt` (skip if you need less).
2. One Bash call that writes the script and runs it on input.txt together, e.g.
   `cat > {script} <<'EOF'` ... `EOF` followed by `python3 {script}` in the same command.
Then reply. Do not test on the example unless the puzzle is tricky or the rules are ambiguous.

Rules:
- {script} reads input.txt and prints ONLY the part {part} answer on the last line. Python 3 standard library
  only. It must finish in under {timeout} seconds.
- Do not read or write any file outside this directory. Do not submit anything; I submit.
{feedback}
When done, reply with exactly one line: ANSWER: <the value your script printed>"""
ONESHOT = os.environ.get("AOC_PROMPT") == "oneshot"
NOTOOLS = os.environ.get("AOC_PROMPT") == "notools"   # one call, no tools (see notools.py)
PREWARM = NOTOOLS and os.environ.get("AOC_PREWARM") == "1"
# Opt-in (AOC_WARM=1, needs AOC_PROMPT=notools): one persistent stream-json claude process per agent,
# started before the puzzle unlocks; part 2 and feedback retries are further messages on it.
WARM = NOTOOLS and os.environ.get("AOC_WARM") == "1"
WARM_LEAD = 90  # seconds before the unlock to start the processes (idle survival measured up to 180 s)
# AoC refuses any answer for ~5 s after the previous one was accepted (Máté, 2026-12-01). Waiting it out
# locally saves the round trip of a refused submit plus the +1 s rounding of the "too recently" path.
# The clock starts when our "right" response ARRIVES, i.e. after AoC logged the submit, and the next
# request still has to travel there, so 5.0 here is already slightly more than 5.0 on AoC's side.
SUBMIT_COOLDOWN = float(os.environ.get("AOC_SUBMIT_COOLDOWN", "5.0"))
# Fire the first part 2 submit this many seconds BEFORE the computed cooldown end (a refused submit is retried at once
# on the warm connection, so firing early costs one round trip at worst). 0 = aim at the estimated cooldown end.
SUBMIT_EARLY = float(os.environ.get("AOC_SUBMIT_EARLY", "0.0"))
# The warm claude process needs no files: run it outside any CLAUDE.md tree (inside this clone's parents the CLI loads
# ~20k tokens of project instructions; measured 2026-12-02: 21.8k vs 2.4k prompt tokens, first token ~100 ms sooner).
CLAUDE_CWD = os.environ.get("AOC_CLAUDE_CWD") or os.path.join(tempfile.gettempdir(), "aoc-claude-cwd")
TOOLS = "Read,Write,Edit,Bash(python3:*),Bash(ls:*),Bash(head:*),Bash(wc:*)" + (",Bash(cat:*)" if ONESHOT else "")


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
        self.sessions = {}
        self.script_procs = {}

    def log(self, event, **kw):
        rec = {"t": now(), "ts": round(time.time(), 3), "event": event, **kw}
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
        if WARM:
            res = self.run_agent_warm(name, part, feedback, spec, style, script)
            if res is not None:
                return res
            # dead process or no code: fall through to the fresh notools call, then the tool agent
        # notools only for the first try; a feedback round (wrong answer, crash, no code) falls back
        # to the regular tool-using agent, which can read the puzzle again and test on the example.
        if NOTOOLS and not feedback:
            return self.run_agent_notools(name, part, feedback, spec, style, model, effort, script)
        prompt = (PROMPT_ONESHOT if ONESHOT else PROMPT).format(
            year=self.year, day=self.day, part=part, style=style, script=script, timeout=self.timeout,
            p2note=", now including part 2; your part 1 script may be reused" if part == 2 else "",
            feedback=feedback)
        cmd = [CLAUDE, "-p", prompt, "--model", model,
               "--allowedTools", TOOLS,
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

    def run_agent_notools(self, name, part, feedback, spec, style, model, effort, script):
        with open(os.path.join(self.dir, "puzzle.md")) as f:
            puzzle = f.read()
        with open(os.path.join(self.dir, "input.txt")) as f:
            inp = f.read()
        prompt = notools.build_prompt(self.year, self.day, part, puzzle, inp, style, self.timeout, feedback,
                                      head_ok=part == 1 and not feedback)
        t0 = time.time()
        self.log("agent_start", agent=name, model=spec, part=part, feedback=bool(feedback), mode="notools")
        proc = getattr(self, "warm", {}).pop((name, part), None) or notools.start(model, effort, self.dir, self.child_env())
        self.procs[name] = proc
        text, meta = notools.send(proc, prompt, self.agent_seconds)
        if self.solved.is_set():
            return name, None
        code = notools.extract(text)
        if code:
            with open(os.path.join(self.dir, script), "w") as f:
                f.write(code)
        elif os.path.exists(os.path.join(self.dir, script)):
            os.remove(os.path.join(self.dir, script))
        self.log("agent_done", agent=name, part=part, seconds=round(time.time() - t0, 1),
                 has_code=bool(code), **meta)
        return name, script

    def run_agent_warm(self, name, part, feedback, spec, style, script):
        """Ask the persistent process. Returns (name, script) / (name, None) like run_agent, or None when
        the caller must fall back (no live process, timeout, no code block in the reply)."""
        sess = self.sessions.get(name)
        if sess is None or not sess.alive():
            return None
        with open(os.path.join(self.dir, "puzzle.md")) as f:
            puzzle = f.read()
        if feedback and sess.asked:
            prompt = notools.FEEDBACK_MSG.format(feedback=feedback.strip(), part=part)
        elif part == 1 or not sess.asked:
            with open(os.path.join(self.dir, "input.txt")) as f:
                inp = f.read()
            text1, _ = notools.split_parts(puzzle)
            prompt = notools.build_prompt(self.year, self.day, part, text1 if part == 1 else puzzle, inp, style,
                                          self.timeout, feedback, head_ok=part == 1 and not feedback)
        else:
            _, text2 = notools.split_parts(puzzle)
            prompt = (notools.build_next_prompt(part, text2, style, self.timeout, feedback) if text2 else
                      notools.FEEDBACK_MSG.format(feedback=f"Part {part} puzzle text:\n{puzzle}", part=part))
        # AOC_INPUT_HEAD: part 1 saw only the head of the input; every later message on this session carries the
        # full input once (part 2 and retries are where the structure of the whole input matters, e.g. day 7)
        if not getattr(sess, "full_input", False) and sess.asked:
            with open(os.path.join(self.dir, "input.txt")) as f:
                inp = f.read()
            if notools.input_was_cut(inp):
                prompt += notools.FULL_INPUT_MSG.format(input=inp.rstrip("\n"))
            sess.full_input = True
        elif not sess.asked and not (part == 1 and not feedback):
            sess.full_input = True  # this first message already carries the full input
        t0 = time.time()
        self.log("agent_start", agent=name, model=spec, part=part, feedback=bool(feedback), mode="warm")
        text, meta = sess.ask(prompt, self.agent_seconds)
        if self.solved.is_set():
            return name, None
        code = notools.extract(text) if text else None
        if text is not None:
            sess.asked = True
        self.log("agent_done", agent=name, part=part, seconds=round(time.time() - t0, 1),
                 has_code=bool(code), mode="warm", **meta)
        if not code:
            return None
        with open(os.path.join(self.dir, script), "w") as f:
            f.write(code)
        return name, script

    def start_sessions(self):
        """Start the persistent processes. A live run first waits until WARM_LEAD seconds before the
        unlock (05:00 UTC = 06:00 Budapest), so the idle time stays inside the measured survival range."""
        if not self.dry_run:
            unlock = dt.datetime(self.year, 12, self.day, 5, 0, 0, tzinfo=dt.timezone.utc).timestamp()
            wait = unlock - WARM_LEAD - time.time()
            if wait > 0:
                self.log("warm_wait", seconds=round(wait))
                time.sleep(wait)
        os.makedirs(CLAUDE_CWD, exist_ok=True)
        for n, (spec, _) in AGENTS.items():
            m, _, e = spec.partition(":")
            self.sessions[n] = notools.Session(m, e, CLAUDE_CWD, self.child_env())
        # keep-alive connections for the part 1 submit and the part 2 refetch, opened ~1.5 s before the unlock
        unlock = aoc.unlock_epoch(self.year, self.day)
        threading.Thread(target=lambda: (aoc.sleep_until(unlock - 1.5), aoc.warm("submit", "main")),
                         daemon=True).start()
        self.log("warm_started", agents=list(self.sessions))

    def stop_agents(self):
        self.solved.set()
        for proc in list(self.script_procs.values()):
            if proc.poll() is None:
                proc.kill()
        for name, proc in self.procs.items():
            if proc.poll() is None:
                proc.kill()
                self.log("agent_stopped", agent=name, reason="other agent already solved it")
        for name, sess in self.sessions.items():  # idle sessions (the winner's) stay for part 2
            if sess.busy:
                sess.kill()
                self.log("agent_stopped", agent=name, reason="other agent already solved it", mode="warm")

    def run_script(self, script):
        path = os.path.join(self.dir, script)
        if not os.path.exists(path):
            return None, None, "missing"
        t0 = time.time()
        # Popen, not run: stop_agents must be able to kill a script still running in another agent's thread.
        proc = subprocess.Popen([sys.executable, script], cwd=self.dir, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, stdin=subprocess.DEVNULL, text=True)
        self.script_procs[script] = proc
        try:
            stdout, stderr = proc.communicate(timeout=self.timeout)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.communicate()
            return None, self.timeout, "timeout"
        finally:
            self.script_procs.pop(script, None)
        secs = round(time.time() - t0, 2)
        lines = [ln.strip() for ln in stdout.splitlines() if ln.strip()]
        if proc.returncode != 0 or not lines:
            if self.solved.is_set():
                return None, secs, "stopped"
            return None, secs, f"error rc={proc.returncode}: {stderr.strip()[-200:]}"
        return lines[-1], secs, "ok"

    def agent_and_script(self, name, part, feedback):
        """One pool task: ask the agent, then run its script in this same thread, so one agent's slow or
        hanging script never delays another agent's script (day 10: b's script waited 8.3 s behind a's
        timeout). Only the submit stays in the main loop."""
        name, script = self.run_agent(name, part, feedback)
        if script is None or self.solved.is_set():
            return name, None, None
        return name, script, self.run_script(script)

    def check(self, part, answer):
        if self.dry_run:
            if len(self.known_answers) >= part:
                ok = str(answer) == self.known_answers[part - 1]
                return ("right" if ok else "wrong"), 0, f"dry-run, accepted answer {self.known_answers[part - 1]}"
            return "unknown", 0, "dry-run without a known answer"
        if getattr(self, "last_right", 0):
            # last_right = when the "right" response ARRIVED; AoC logged it about half a round trip earlier, so the
            # cooldown ends at last_right + COOLDOWN - rtt/2 on AoC's clock, and a request needs another rtt/2 to get
            # there: leave at last_right + COOLDOWN - rtt.
            send_at = self.last_right + SUBMIT_COOLDOWN - self.last_right_rtt - SUBMIT_EARLY
            if send_at > time.time():
                self.log("submit_cooldown", part=part, seconds=round(send_at - time.time(), 2))
                aoc.sleep_until(send_at)  # time.sleep overshoots by 70-150 ms on this Mac
        tries, prev = 0, None
        while True:
            verdict, wait, msg = aoc.submit(self.year, self.day, part, answer)
            if verdict == "right":
                self.last_right = time.time()
                self.last_right_rtt = aoc.LAST_RTT
            if verdict != "wait":
                return verdict, wait, msg
            tries += 1
            self.log("submit_wait", part=part, seconds=wait, tries=tries)
            # "You have Ns left" is whole seconds and a refused submit costs one warm round trip: while <= 2 s are
            # left, just retry at once. If the number goes UP, a refused submit restarted the clock: back off.
            if wait <= 2 and tries <= 25 and (prev is None or wait <= prev):
                prev = wait
                continue
            prev = wait
            time.sleep(wait + 1)

    def solve_part(self, part, rounds=2):
        tried = {}
        feedback = ""
        rnd = 0
        while rnd < rounds + (CRASH_ROUNDS if not any(v == "wrong" for v in tried.values()) else 0):
            rnd += 1
            errors = []
            self.procs, self.script_procs, self.solved = {}, {}, threading.Event()
            with cf.ThreadPoolExecutor(max_workers=len(AGENTS)) as pool:
                futures = [pool.submit(self.agent_and_script, n, part, feedback) for n in AGENTS]
                for fut in cf.as_completed(futures):
                    name, script, res = fut.result()
                    if script is None or self.solved.is_set():
                        continue
                    answer, secs, status = res
                    self.log("script_run", agent=name, part=part, status=status, seconds=secs, answer=answer)
                    if status != "ok":
                        errors.append(status[-600:])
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
            # Tell the model what actually went wrong: rejected answers AND script errors. Before v12 a
            # crash left `tried` empty, so the retry got "rejected: ." and no traceback (day 7 part 2).
            parts = []
            if tried:
                parts.append("Previous answers were rejected by Advent of Code: "
                             + ", ".join(f"{a} was {v}" for a, v in tried.items()) + ".")
            if errors:
                parts.append("Your script failed when run on the real input:\n" + "\n".join(errors[-2:]))
            if not parts:
                parts.append("Your previous reply produced no usable answer.")
            feedback = ("\n" + "\n".join(parts) + "\nRe-read the puzzle carefully (edge cases, off-by-one, "
                        "overflow, what exactly is asked; check how the real input differs from the example) "
                        "and fix the script.")
        self.log("part_failed", part=part, tried=tried)
        return None

    def run(self):
        try:
            return self._run()
        finally:
            for sess in self.sessions.values():  # only the processes started here
                sess.close()

    def _run(self):
        start = time.time()
        self.log("start", year=self.year, day=self.day, dry_run=self.dry_run, timeout=self.timeout)
        if PREWARM:  # start the claude processes now; the prompt is written once the puzzle is fetched
            self.warm = {}
            for n, (spec, _) in AGENTS.items():
                m, _, e = spec.partition(":")
                self.warm[(n, 1)] = notools.start(m, e, self.dir, self.child_env())
        if WARM:
            self.start_sessions()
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
