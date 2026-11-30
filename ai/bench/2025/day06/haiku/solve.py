import sys
from math import prod

lines = open("input.txt").read().split("\n")
lines = [l for l in lines if l.strip() != ""]
W = max(len(l) for l in lines)
grid = [l.ljust(W) for l in lines]
ops_row = grid[-1]
num_rows = grid[:-1]

# Part 1: split on whitespace, each problem = column of tokens
tokens = [l.split() for l in lines]
ops = tokens[-1]
nums = tokens[:-1]
p1 = 0
for i, op in enumerate(ops):
    vals = [int(r[i]) for r in nums]
    p1 += sum(vals) if op == "+" else prod(vals)
print("part1:", p1)

# Part 2: split into problems by all-space columns; read each column as a number
blank = [all(r[c] == " " for r in grid) for c in range(W)]
p2 = 0
c = 0
while c < W:
    if blank[c]:
        c += 1
        continue
    start = c
    while c < W and not blank[c]:
        c += 1
    cols = range(start, c)
    op = ops_row[start:c].strip()
    vals = []
    for col in cols:
        digits = "".join(r[col] for r in num_rows).strip()
        if digits:
            vals.append(int(digits))
    p2 += sum(vals) if op == "+" else prod(vals)
print("part2:", p2)
