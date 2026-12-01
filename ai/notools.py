"""Opt-in 'notools' variant (AOC_PROMPT=notools, not the default): one `claude -p` call with every
tool disabled. The prompt carries the puzzle and the input, the model replies with one python code
block, the caller extracts and runs it. No tool turns, so one model round trip per attempt.

Pre-warm: start() launches the claude process with an open stdin pipe; send() writes the prompt and
closes stdin once the puzzle text is ready, so the CLI start-up overlaps the puzzle fetch.
"""
import json
import os
import re
import shutil
import subprocess

CLAUDE = os.environ.get("CLAUDE_BIN") or shutil.which("claude") or "claude"
MAX_INPUT = 60_000
HEAD_LINES = 200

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


def build_prompt(year, day, part, puzzle, input_text, style, timeout, feedback=""):
    lines = input_text.splitlines()
    if len(input_text) > MAX_INPUT:
        note = f" (first {HEAD_LINES} of {len(lines)} lines; the script must read the full input.txt)"
        input_text = "\n".join(lines[:HEAD_LINES])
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
