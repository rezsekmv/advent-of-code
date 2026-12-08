"""Opt-in 'notools' variant (AOC_PROMPT=notools, not the default): one `claude -p` call with every
tool disabled. The prompt carries the puzzle and the input, the model replies with one python code
block, the caller extracts and runs it. No tool turns, so one model round trip per attempt.

Pre-warm: start() launches the claude process with an open stdin pipe; send() writes the prompt and
closes stdin once the puzzle text is ready, so the CLI start-up overlaps the puzzle fetch.
"""
import json
import os
import queue
import re
import shutil
import subprocess
import threading
import time

CLAUDE = os.environ.get("CLAUDE_BIN") or shutil.which("claude") or "claude"
MAX_INPUT = 60_000
HEAD_LINES = 200
# AOC_INPUT_HEAD=N (0 = off): the first part 1 prompt shows only the first N input lines (plus the start of every later
# blank-line-separated section); part 2 and retries get the full input (run_day.py). Bench 2026-12-08: part 1 of day 7
# 7.0 -> 3.8 s; cutting part 2 too gave wrong answers on day 7, so it never is.
INPUT_HEAD = int(os.environ.get("AOC_INPUT_HEAD", "0"))

SYSTEM = "You solve Advent of Code puzzles. Reply with exactly one ```python code block and nothing else."

PROMPT = """Advent of Code {year} day {day}, part {part}. Answer as fast as possible: reply with exactly one
```python code block and no other text (no tools are available, so do not try to run anything).

The script must: read input.txt from the current directory, use only the Python 3 standard library,
finish in under {timeout} seconds, and print ONLY the part {part} answer on its last line.
{style}
{feedback}
=== puzzle ===
{puzzle}
=== input.txt{input_note} ===
{input}
"""


SECTION_LINES = 3   # lines shown from the start of each later section
MAX_SECTIONS = 8    # later sections shown at most


def section_heads(lines, head):
    """When the input is split by blank lines, a head cut can hide whole sections (e.g. rules, then data).
    Returns '...' + the first SECTION_LINES lines of each section that starts after line `head`."""
    out, n, last = [], 0, head  # last = index after the last line shown
    for i in range(max(head - 1, 0), len(lines) - 1):
        if lines[i].strip() or not lines[i + 1].strip():
            continue
        if n >= MAX_SECTIONS:
            break
        out += ["...", ""] + lines[i + 1:i + 1 + SECTION_LINES]
        n, last = n + 1, min(i + 1 + SECTION_LINES, len(lines))
    if out and last < len(lines):
        out.append("...")
    return out


def build_prompt(year, day, part, puzzle, input_text, style, timeout, feedback="", head_ok=True):
    lines = input_text.splitlines()
    head = INPUT_HEAD if head_ok and INPUT_HEAD and len(lines) > INPUT_HEAD else (HEAD_LINES if len(input_text) > MAX_INPUT else 0)
    if head:
        note = f" (first {head} of {len(lines)} lines; the script must read the full input.txt)"
        shown = lines[:head]
        later = section_heads(lines, head)
        if later:
            note = (f" (first {head} of {len(lines)} lines, then the first lines of each later blank-line-separated"
                    f" section, '...' marks skipped lines; the script must read the full input.txt)")
            shown += later
        input_text = "\n".join(shown)
    else:
        note = ""
    return PROMPT.format(year=year, day=day, part=part, timeout=timeout, style=style, feedback=feedback,
                         puzzle=puzzle.strip(), input_note=note, input=input_text.rstrip("\n"))


def command(model, effort=""):
    cmd = [CLAUDE, "-p", "--model", model, "--output-format", "json", "--tools", "",
           "--system-prompt", SYSTEM, "--disable-slash-commands", "--no-session-persistence",
           "--strict-mcp-config"]
    if effort:
        cmd += ["--effort", effort]
    return cmd


def start(model, effort, cwd, env):
    """Launch claude with stdin open; the prompt is written later by send()."""
    return subprocess.Popen(command(model, effort), cwd=cwd, env=env, stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def send(proc, prompt, timeout):
    """Write the prompt, close stdin, wait. Returns (reply_text, meta)."""
    try:
        stdout, stderr = proc.communicate(prompt, timeout=timeout)
    except subprocess.TimeoutExpired:
        proc.kill()
        return "", {"timeout": True}
    meta = {}
    text = ""
    try:
        j = json.loads(stdout)
        text = j.get("result") or ""
        meta = {"cost_usd": j.get("total_cost_usd"), "turns": j.get("num_turns")}
    except ValueError:
        meta = {"error": (stderr or stdout)[-300:]}
    return text, meta


def extract(text):
    """Last python code block of the reply (or None)."""
    blocks = re.findall(r"```(?:python|py)?\s*\n(.*?)```", text, flags=re.S)
    return blocks[-1] if blocks else None


# ---- Persistent session (AOC_WARM=1) --------------------------------------------------------------
# One long-lived `claude -p --input-format stream-json` process per agent: the CLI start-up (~1.8 s) is
# paid before the puzzle unlocks, and part 2 (or a feedback retry) is one more message on the same process,
# whose context already holds part 1.

PROMPT_NEXT = """Part {part} of the same puzzle is now open. Same rules as before: reply with exactly one
```python code block and nothing else; the script reads input.txt from the current directory, uses only the
Python 3 standard library, finishes in under {timeout} seconds, and prints ONLY the part {part} answer on its
last line. input.txt is unchanged.
{style}
{feedback}
=== new puzzle text ===
{puzzle}
"""

FEEDBACK_MSG = """{feedback}
Reply again with exactly one ```python code block and nothing else (the full corrected script for part {part}).
"""


# AOC_TERSE=1 (v10, 2026-12-03): the reply must start with the code fence, no prose. Speed probe on
# 2026 days 1-3 (3 reps, sonnet:low warm): fence close median 1.29 s / 1.67 s vs 2.03 s / 3.03 s, 0 wrong
# in 18 units; no gain on a day where the model thinks first (day 3). Unset or 0 = the previous prompts.
TERSE = os.environ.get("AOC_TERSE") == "1"
TERSE_SUFFIX = "\nStart your reply with ```python on the very first line. No explanation before or after the code."
if TERSE:
    SYSTEM = ("You solve Advent of Code puzzles. Your reply starts with ```python immediately: "
              "code only, no prose, no comments.")
    PROMPT += TERSE_SUFFIX
    PROMPT_NEXT += TERSE_SUFFIX
    FEEDBACK_MSG += TERSE_SUFFIX


def split_parts(puzzle):
    """(part one text, part two text or ''): the live page shows part two only after the first star."""
    i = puzzle.find("--- Part Two ---")
    if i < 0:
        return puzzle, ""
    return puzzle[:i].rstrip() + "\n", puzzle[i:]


def build_next_prompt(part, puzzle_part2, style, timeout, feedback=""):
    return PROMPT_NEXT.format(part=part, timeout=timeout, style=style, feedback=feedback,
                              puzzle=puzzle_part2.strip())


def stream_command(model, effort=""):
    cmd = command(model, effort)
    i = cmd.index("json")  # --output-format json -> stream-json (needs --verbose)
    cmd[i] = "stream-json"
    # partial messages: the code block can be taken the moment its closing fence streams in
    return cmd + ["--input-format", "stream-json", "--verbose", "--include-partial-messages"]


FENCE = re.compile(r"```(?:python|py)?\s*\n.*?```", re.S)


class Session:
    """Persistent stream-json claude process. ask() sends one user message and waits for its result."""

    def __init__(self, model, effort, cwd, env):
        self.busy = False
        self.owed = False  # an early-returned reply whose final result line has not been read yet
        self.dead = False
        self.asked = False  # True once a reply came back: the context then holds the earlier part
        self.lines = queue.Queue()
        self.proc = subprocess.Popen(stream_command(model, effort), cwd=cwd, env=env, stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        threading.Thread(target=self._pump, daemon=True).start()

    def _pump(self):
        for line in self.proc.stdout:
            self.lines.put(line)
        self.lines.put(None)

    def alive(self):
        return not self.dead and self.proc.poll() is None

    def _drain_owed(self):
        """After an early return the reply's remaining stream lines (and its result) are still coming."""
        t0 = time.time()
        while self.owed and time.time() - t0 < 10:
            try:
                line = self.lines.get(timeout=1)
            except queue.Empty:
                continue
            if line is None:
                self.dead = True
                return
            if '"type":"result"' in line:
                self.owed = False
        self.owed = False

    def ask(self, prompt, timeout):
        """Returns (reply_text, meta); reply_text is None when the process is dead or timed out.
        The reply is returned as soon as the first code block is closed (meta["early"]), not at the result line."""
        if not self.alive():
            return None, {"warm_dead": True}
        self._drain_owed()
        while not self.lines.empty():  # drop stale lines (e.g. an init event) from before this message
            self.lines.get_nowait()
        self.busy = True
        t0 = time.time()
        text = ""
        trace = {}  # first thinking / first text event, seconds after the send: observation only
        try:
            self.proc.stdin.write(json.dumps({"type": "user", "message": {"role": "user", "content": prompt}}) + "\n")
            self.proc.stdin.flush()
            while True:
                left = timeout - (time.time() - t0)
                if left <= 0:
                    self.kill()
                    return None, {"timeout": True}
                try:
                    line = self.lines.get(timeout=left)
                except queue.Empty:
                    continue
                if line is None:
                    self.dead = True
                    return None, {"warm_dead": True}
                if "think_s" not in trace and ('"thinking_delta"' in line or '"type":"thinking"' in line):
                    trace["think_s"] = round(time.time() - t0, 3)
                if '"text_delta"' in line:
                    if "text_s" not in trace:
                        trace["text_s"] = round(time.time() - t0, 3)
                    try:
                        j = json.loads(line)
                        text += j["event"]["delta"]["text"]
                    except (ValueError, KeyError, TypeError):
                        continue
                    if "```" in text and FENCE.search(text):
                        self.owed = True
                        return text, {"warm": True, "early": True, "first_block_s": round(time.time() - t0, 3), **trace}
                    continue
                if '"type":"result"' not in line:
                    continue
                try:
                    j = json.loads(line)
                except ValueError:
                    continue
                if j.get("type") != "result":
                    continue
                if j.get("is_error"):
                    return None, {"error": str(j.get("result"))[-300:]}
                return j.get("result") or "", {"cost_usd": j.get("total_cost_usd"), "turns": j.get("num_turns"),
                                               "warm": True, **trace}
        except (BrokenPipeError, OSError):
            self.dead = True
            return None, {"warm_dead": True}
        finally:
            self.busy = False

    def kill(self):
        self.dead = True
        if self.proc.poll() is None:
            self.proc.kill()
        try:
            self.proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            pass

    def close(self):
        """End of run: close stdin so the CLI exits by itself, kill it if it does not."""
        self.dead = True
        try:
            self.proc.stdin.close()
        except OSError:
            pass
        try:
            self.proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            self.kill()


FULL_INPUT_MSG = "\n=== full input.txt (earlier you saw only its first lines; check its structure) ===\n{input}\n"


def input_was_cut(input_text):
    return bool(INPUT_HEAD) and len(input_text.splitlines()) > INPUT_HEAD
