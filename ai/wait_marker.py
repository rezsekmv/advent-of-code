"""Wait until the main pipeline marked a part solved (needed before part 2 text is visible).

Usage: python3 wait_marker.py <year> <day> <part> [max_seconds=1800]
"""
import os
import sys
import time

import aoc

year, day, part = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
limit = float(sys.argv[4]) if len(sys.argv) > 4 else 1800
marker = os.path.join(aoc.day_dir(year, day), f".solved_p{part}")
t0 = time.time()
while not os.path.exists(marker):
    if time.time() - t0 > limit:
        print("NOT SOLVED YET")
        sys.exit(1)
    time.sleep(1)
print(f"part {part} solved by the main pipeline after {time.time() - t0:.0f}s of waiting")
