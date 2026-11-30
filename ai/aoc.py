"""Advent of Code client for the AI workflow: fetch puzzle text and input, submit answers.

Stdlib only. The session cookie comes from the AOC_SESSION environment variable and is
never written to disk. Inputs stay local (git-ignored): the AoC author asks people not to
publish puzzle inputs.

Usage:
  python3 aoc.py fetch  <year> <day>            # writes <year>/dayDD/puzzle.md + input.txt
  python3 aoc.py submit <year> <day> <part> <answer>
  python3 aoc.py answers <year> <day>           # answers already accepted for this account
"""
import html
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://adventofcode.com"
# AoC asks automated tools to identify themselves; no personal data here.
USER_AGENT = "aoc-ai-workflow (private leaderboard tooling; github.com/rezsekmv/advent-of-code)"
HERE = os.path.dirname(os.path.abspath(__file__))


def day_dir(year, day):
    path = os.path.join(HERE, str(year), f"day{int(day):02d}")
    os.makedirs(path, exist_ok=True)
    return path


def _request(url, data=None):
    session = os.environ.get("AOC_SESSION", "").strip()
    session_file = os.path.join(HERE, ".aoc-session")
    if not session and os.path.exists(session_file):
        with open(session_file) as f:
            session = f.read().strip()
    if not session:
        sys.exit("No AoC session: set AOC_SESSION or put the cookie into ai/.aoc-session")
    headers = {"Cookie": f"session={session}", "User-Agent": USER_AGENT}
    body = None
    if data is not None:
        body = urllib.parse.urlencode(data).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    req = urllib.request.Request(url, data=body, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8")


def html_to_text(fragment):
    text = re.sub(r"<pre><code>(.*?)</code></pre>",
                  lambda m: "\n```\n" + m.group(1) + "\n```\n", fragment, flags=re.S)
    text = re.sub(r"<code><em>(.*?)</em></code>|<em><code>(.*?)</code></em>",
                  lambda m: "`**" + (m.group(1) or m.group(2)) + "**`", text, flags=re.S)
    text = re.sub(r"<code>(.*?)</code>", r"`\1`", text, flags=re.S)
    text = re.sub(r"<em[^>]*>(.*?)</em>", r"**\1**", text, flags=re.S)
    text = re.sub(r"<h2[^>]*>(.*?)</h2>", r"\n## \1\n", text, flags=re.S)
    text = re.sub(r"<li>", "- ", text)
    text = re.sub(r"</p>|</li>|</ul>", "\n", text)
    text = re.sub(r"<[^>]+>", "", text)
    return html.unescape(text).strip() + "\n"


def fetch_puzzle(year, day):
    page = _request(f"{BASE}/{year}/day/{int(day)}")
    articles = re.findall(r"<article[^>]*>(.*?)</article>", page, flags=re.S)
    if not articles:
        raise RuntimeError("no puzzle article on the page")
    answers = re.findall(r"Your puzzle answer was <code>(.*?)</code>", page)
    return "\n".join(html_to_text(a) for a in articles), answers


def fetch(year, day, wait=True, max_wait=600):
    """Fetch puzzle + input. Before unlock AoC answers 404: poll until it opens."""
    d = day_dir(year, day)
    deadline = time.time() + max_wait
    while True:
        try:
            puzzle, answers = fetch_puzzle(year, day)
            break
        except (urllib.error.URLError, TimeoutError, RuntimeError, ConnectionError) as e:
            # 404 before unlock, or 5xx / timeouts when the server lags at 06:00: retry every 1 s.
            code = getattr(e, "code", None)
            if code in (400, 401, 403):
                raise
            if wait and time.time() < deadline:
                time.sleep(1)
                continue
            raise
    with open(os.path.join(d, "puzzle.md"), "w") as f:
        f.write(puzzle)
    inp = os.path.join(d, "input.txt")
    if not os.path.exists(inp):
        text = _request(f"{BASE}/{year}/day/{int(day)}/input")
        with open(inp, "w") as f:
            f.write(text)
    return d, answers


WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "ten": 10, "fifteen": 15}


def parse_wait(msg):
    """Seconds to wait before the next submit, from AoC's wording."""
    w = re.search(r"You have (?:(\d+)m )?(\d+)s left to wait", msg)
    if w:
        return int(w.group(1) or 0) * 60 + int(w.group(2))
    w = re.search(r"wait (\w+) minutes?", msg)
    if w:
        n = WORDS.get(w.group(1).lower()) or (int(w.group(1)) if w.group(1).isdigit() else 1)
        return n * 60
    return 60


def submit(year, day, part, answer):
    """Returns (verdict, wait_seconds, message). verdict: right | wrong | high | low | wait | done | unknown.

    Several pipelines may run at once (e.g. the script and a Claude orchestrator), so submits are
    serialized with a file lock, and a part already marked solved is never submitted again.
    """
    import fcntl
    d = day_dir(year, day)
    marker = os.path.join(d, f".solved_p{part}")
    with open(os.path.join(d, ".submit.lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if os.path.exists(marker):
            with open(marker) as f:
                return "done", 0, f"already solved by another pipeline: {f.read().strip()}"
        page = _request(f"{BASE}/{year}/day/{int(day)}/answer", {"level": str(part), "answer": str(answer)})
        m = re.search(r"<article[^>]*>(.*?)</article>", page, flags=re.S)
        msg = html_to_text(m.group(1)) if m else page[:500]
        if "That's the right answer" in msg:
            with open(marker, "w") as f:
                f.write(str(answer))
            return "right", 0, msg
    if "Did you already complete it" in msg:
        return "done", 0, msg
    wait = parse_wait(msg)
    if "too recently" in msg:
        return "wait", wait, msg
    if "too high" in msg:
        return "high", wait, msg
    if "too low" in msg:
        return "low", wait, msg
    if "not the right answer" in msg:
        return "wrong", wait, msg
    return "unknown", wait, msg


def leaderboard(year, board_id):
    """Private leaderboard JSON. AoC asks not to fetch it more often than every 15 minutes."""
    import json
    data = json.loads(_request(f"{BASE}/{year}/leaderboard/private/view/{board_id}.json"))
    rows = []
    for m in data.get("members", {}).values():
        days = m.get("completion_day_level", {})
        rows.append({"name": m.get("name") or f"anon #{m.get('id')}", "score": m.get("local_score", 0),
                     "stars": m.get("stars", 0),
                     "days": {d: {p: v.get("get_star_ts") for p, v in parts.items()} for d, parts in days.items()}})
    return sorted(rows, key=lambda r: -r["score"])


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "fetch":
        d, answers = fetch(int(sys.argv[2]), int(sys.argv[3]))
        print(d, answers)
    elif cmd == "submit":
        print(submit(int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])[:2])
    elif cmd == "leaderboard":
        import json
        print(json.dumps(leaderboard(int(sys.argv[2]), sys.argv[3]), ensure_ascii=False, indent=1))
    elif cmd == "answers":
        print(fetch_puzzle(int(sys.argv[2]), int(sys.argv[3]))[1])
    else:
        sys.exit(__doc__)
