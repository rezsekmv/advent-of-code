import sys

def best(line, k):
    # greedy: pick the largest digit in each window that still leaves enough digits after it
    out = []
    start = 0
    n = len(line)
    for i in range(k):
        end = n - (k - i - 1)  # last index allowed for this pick (exclusive bound)
        j = max(range(start, end), key=lambda x: (line[x], -x))
        out.append(line[j])
        start = j + 1
    return int("".join(out))

lines = [l.strip() for l in open("input.txt") if l.strip()]
print("part1", sum(best(l, 2) for l in lines))
print("part2", sum(best(l, 12) for l in lines))
