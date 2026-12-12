"""Advent of Code client for the AI workflow: fetch puzzle text and input, submit answers.

Stdlib only. The session cookie comes from the AOC_SESSION environment variable and is
never written to disk. Inputs stay local (git-ignored): the AoC author asks people not to
publish puzzle inputs.

Usage:
  python3 aoc.py fetch  <year> <day>            # writes <year>/dayDD/puzzle.md + input.txt
  python3 aoc.py submit <year> <day> <part> <answer>
  python3 aoc.py answers <year> <day>           # answers already accepted for this account
"""
import datetime as dt
import html
import http.client
import os
import re
import socket
import ssl
import sys
import threading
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


HOST = "adventofcode.com"
_CTX = ssl.create_default_context()
LAST_RTT = 0.04  # seconds, round trip of the last POST (submit); used to aim the part 2 submit


def _headers():
    session = os.environ.get("AOC_SESSION", "").strip()
    session_file = os.path.join(HERE, ".aoc-session")
    if not session and os.path.exists(session_file):
        with open(session_file) as f:
            session = f.read().strip()
    if not session:
        sys.exit("No AoC session: set AOC_SESSION or put the cookie into ai/.aoc-session")
    return {"Cookie": f"session={session}", "User-Agent": USER_AGENT}


class Conn:
    """Keep-alive HTTPS connection. A new connection costs ~250 ms (DNS + TCP + TLS 1.3) from this Mac, a request
    on a warm one ~1 round trip (~120 ms). One request at a time per object (the lock)."""

    def __init__(self):
        self.c = None
        self.lock = threading.Lock()

    def connect(self):
        self.close()
        c = http.client.HTTPSConnection(HOST, context=_CTX, timeout=20)
        c.connect()
        c.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.c = c

    def close(self):
        if self.c is not None:
            try:
                self.c.close()
            except OSError:
                pass
            self.c = None

    def request(self, path, data=None):
        headers = _headers()
        body = None
        if data is not None:
            body = urllib.parse.urlencode(data).encode()
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        with self.lock:
            for attempt in (0, 1):
                try:
                    if self.c is None:
                        self.connect()
                    t0 = time.time()
                    self.c.request("POST" if body is not None else "GET", path, body=body, headers=headers)
                    resp = self.c.getresponse()
                    raw = resp.read()
                    break
                except (http.client.RemoteDisconnected, BrokenPipeError, ConnectionResetError):
                    # stale keep-alive connection (the server closed it while idle): reconnect once
                    self.close()
                    if attempt:
                        raise
                except (http.client.HTTPException, OSError):
                    self.close()
                    raise
        global LAST_RTT
        if body is not None:
            LAST_RTT = time.time() - t0
        if resp.status >= 300:  # urllib raised HTTPError for 4xx/5xx; redirects are not expected on these paths
            raise urllib.error.HTTPError(BASE + path, resp.status, resp.reason, resp.headers, None)
        return raw.decode("utf-8")


_pool = {}


def conn(name="main"):
    return _pool.setdefault(name, Conn())


def warm(*names):
    """Open the named connections now (call ~2 s before the unlock)."""
    for n in names:
        try:
            conn(n).connect()
        except OSError:
            pass


def _request(url, data=None, name="main"):
    return conn(name).request(url[len(BASE):], data)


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


def parse_page(page):
    articles = re.findall(r"<article[^>]*>(.*?)</article>", page, flags=re.S)
    if not articles:
        raise RuntimeError("no puzzle article on the page")
    answers = re.findall(r"Your puzzle answer was <code>(.*?)</code>", page)
    return "\n".join(html_to_text(a) for a in articles), answers


def fetch_puzzle(year, day):
    return parse_page(_request(f"{BASE}/{year}/day/{int(day)}"))


def sleep_until(t):
    """time.sleep overshoots by 70-150 ms on this Mac (timer coalescing, measured 2026-12-02), so sleep coarsely and
    spin for the last 0.25 s (busy wait overshoot: < 0.1 ms)."""
    left = t - time.time() - 0.25
    if left > 0:
        time.sleep(left)
    while time.time() < t:
        pass


def unlock_epoch(year, day):
    return dt.datetime(int(year), 12, int(day), 5, 0, 0, tzinfo=dt.timezone.utc).timestamp()


# Gentle polling around the unlock: ONE poller per resource (page, input) on its own warm connection, one attempt
# every POLL_STEP s (0.2 s), the two resources offset by half a step, so about 10 requests/s in total. The first attempt
# leaves POLL_LEAD s before the unlock (it needs ~60 ms to reach the server). After POLL_WINDOW s: 1 s polling.
# CLOCK_BEHIND: how many seconds this Mac's clock is behind true time (`sntp time.apple.com`: +0.042 on 2026-12-02).
POLL_LEAD = float(os.environ.get("AOC_POLL_LEAD", "0.10"))
POLL_STEP = float(os.environ.get("AOC_POLL_STEP", "0.2"))
POLL_WINDOW = 3.0
CLOCK_BEHIND = float(os.environ.get("AOC_CLOCK_BEHIND", "0"))


def _poll(path, i, unlock, out, stop, wake):
    c = Conn()
    sleep_until(unlock - 2.0)  # connect 2 s before the unlock (DNS + TCP + TLS are paid before it)
    try:
        c.connect()
    except OSError:
        pass
    nxt = unlock - POLL_LEAD + CLOCK_BEHIND + i * POLL_STEP / 2
    while not stop.is_set():
        sleep_until(nxt)
        try:
            out[path] = c.request(path)
            wake.set()
            return
        except urllib.error.HTTPError as e:
            if e.code in (400, 401, 403):
                out[path] = e
                wake.set()
                return
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError, http.client.HTTPException):
            pass
        if time.time() > unlock + POLL_WINDOW:
            stop.wait(1)  # outside the window: 1 s polling
            nxt = time.time()
        else:
            nxt += POLL_STEP


def fetch(year, day, wait=True, max_wait=600):
    """Fetch puzzle + input. Before unlock AoC answers 404: poll tightly around the unlock instant, page and input
    in parallel on warm connections. Without `wait`, or after the unlock, a plain request."""
    d = day_dir(year, day)
    inp = os.path.join(d, "input.txt")
    page_path = f"/{year}/day/{int(day)}"
    paths = [page_path] + ([] if os.path.exists(inp) else [page_path + "/input"])
    unlock = unlock_epoch(year, day)
    out, stop, wake = {}, threading.Event(), threading.Event()
    if wait and time.time() < unlock + 1:
        threads = [threading.Thread(target=_poll, args=(p, i, unlock, out, stop, wake), daemon=True)
                   for i, p in enumerate(paths)]
        for t in threads:
            t.start()
        deadline = time.time() + max_wait
        while not all(p in out for p in paths):
            if time.time() > deadline:
                stop.set()
                raise TimeoutError("puzzle did not unlock in time")
            wake.wait(1)  # woken by a poller, no timer slack
            wake.clear()
        stop.set()
    else:  # already unlocked (part 2 refetch, dry runs): sequential requests on the warm main connection
        deadline = time.time() + max_wait
        for p in paths:
            while True:
                try:
                    out[p] = conn().request(p)
                    break
                except (urllib.error.URLError, TimeoutError, ConnectionError, OSError, http.client.HTTPException) as e:
                    if getattr(e, "code", None) in (400, 401, 403):
                        out[p] = e
                        break
                    if wait and time.time() < deadline:
                        time.sleep(1)
                        continue
                    raise
    for p in paths:
        if isinstance(out[p], Exception):
            raise out[p]
    puzzle, answers = parse_page(out[page_path])
    with open(os.path.join(d, "puzzle.md"), "w") as f:
        f.write(puzzle)
    if len(paths) > 1:
        with open(inp, "w") as f:
            f.write(out[paths[1]])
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
        page = _request(f"{BASE}/{year}/day/{int(day)}/answer", {"level": str(part), "answer": str(answer)},
                        name="submit")
        m = re.search(r"<article[^>]*>(.*?)</article>", page, flags=re.S)
        msg = html_to_text(m.group(1)) if m else page[:500]
        # The final day's part 2 is a free star: its submit answers with the completion text, not "right".
        if "That's the right answer" in msg or "finished every puzzle" in msg:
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
