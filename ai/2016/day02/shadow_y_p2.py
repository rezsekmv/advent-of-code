#!/usr/bin/env python3
"""AoC 2016 day 2 part 2: diamond keypad."""

INPUT = "/Users/tony/marveen/projects/advent-of-code/ai/2016/day02/input.txt"

GRID = [
    "  1  ",
    " 234 ",
    "56789",
    " ABC ",
    "  D  ",
]
DIRS = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}


def solve(text):
    r, c = 2, 0
    out = []
    for line in text.split():
        for ch in line:
            d = DIRS.get(ch)
            if d is None:
                continue
            nr, nc = r + d[0], c + d[1]
            if 0 <= nr < 5 and 0 <= nc < 5 and GRID[nr][nc] != " ":
                r, c = nr, nc
        out.append(GRID[r][c])
    return "".join(out)


if __name__ == "__main__":
    assert solve("ULL\nRRDDD\nLURDL\nUUUUD\n") == "5DB3"
    with open(INPUT) as f:
        print(solve(f.read()))
