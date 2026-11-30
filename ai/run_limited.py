"""Run a solver script with a hard time limit and print its last output line.

Usage: python3 run_limited.py <script.py> [seconds=10]
Prints "ANSWER <value> <seconds>s", "TIMEOUT" or "ERROR <stderr tail>".
"""
import subprocess
import sys
import time

script = sys.argv[1]
limit = float(sys.argv[2]) if len(sys.argv) > 2 else 10
t0 = time.time()
try:
    out = subprocess.run([sys.executable, script], capture_output=True, text=True, timeout=limit)
except subprocess.TimeoutExpired:
    print("TIMEOUT")
    sys.exit(1)
lines = [ln.strip() for ln in out.stdout.splitlines() if ln.strip()]
if out.returncode or not lines:
    print("ERROR", out.stderr.strip()[-300:])
    sys.exit(1)
print("ANSWER", lines[-1], f"{time.time() - t0:.2f}s")
