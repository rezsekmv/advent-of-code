import sys
from functools import lru_cache

sys.setrecursionlimit(10000)


def load(path):
    g = {}
    for line in open(path):
        line = line.strip()
        if not line:
            continue
        src, rest = line.split(":")
        g[src.strip()] = rest.split()
    return g


def count(g, start, end, required):
    req_index = {n: i for i, n in enumerate(required)}
    full = (1 << len(required)) - 1

    @lru_cache(maxsize=None)
    def walk(node, mask):
        if node == end:
            return 1 if mask == full else 0
        total = 0
        for nxt in g.get(node, []):
            m = mask | (1 << req_index[nxt]) if nxt in req_index else mask
            total += walk(nxt, m)
        return total

    start_mask = (1 << req_index[start]) if start in req_index else 0
    return walk(start, start_mask)


if __name__ == "__main__":
    g = load("input.txt")
    print("part1:", count(g, "you", "out", []))
    print("part2:", count(g, "svr", "out", ["dac", "fft"]))
