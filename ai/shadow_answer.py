"""Record an answer of the shadow orchestrator (it never submits).

Usage: python3 shadow_answer.py <year> <day> <part> <answer> [note]
Appends {t, part, answer, note} to YEAR/dayDD/shadow.jsonl.
"""
import json
import os
import sys
import time

import aoc

year, day, part, answer = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
note = " ".join(sys.argv[5:])
d = aoc.day_dir(year, day)
with open(os.path.join(d, "shadow.jsonl"), "a") as f:
    f.write(json.dumps({"t": time.time(), "iso": time.strftime("%Y-%m-%dT%H:%M:%S"), "event": "answer",
                        "part": part, "answer": answer, "note": note}) + "\n")
print(f"recorded part {part}: {answer}")
