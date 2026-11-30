import re, sys
from functools import lru_cache

def parse(line):
    lights = re.search(r'\[([.#]+)\]', line).group(1)
    target = 0
    for i, c in enumerate(lights):
        if c == '#':
            target |= 1 << i
    buttons = [tuple(map(int, b.split(','))) for b in re.findall(r'\(([\d,]+)\)', line)]
    joltage = tuple(map(int, re.search(r'\{([\d,]+)\}', line).group(1).split(',')))
    return target, buttons, joltage

def part1(target, buttons):
    n = len(buttons)
    masks = [sum(1 << j for j in b) for b in buttons]
    xs = [0] * (1 << n)
    pc = [0] * (1 << n)
    best = None
    if target == 0:
        return 0
    for S in range(1, 1 << n):
        low = S & -S
        i = low.bit_length() - 1
        xs[S] = xs[S ^ low] ^ masks[i]
        pc[S] = pc[S ^ low] + 1
        if xs[S] == target and (best is None or pc[S] < best):
            best = pc[S]
    return best

def part2(nc, buttons, joltage):
    n = len(buttons)
    cnts = [None] * (1 << n)
    sizes = [0] * (1 << n)
    cnts[0] = (0,) * nc
    for S in range(1, 1 << n):
        low = S & -S
        i = low.bit_length() - 1
        prev = S ^ low
        c = list(cnts[prev])
        for j in buttons[i]:
            c[j] += 1
        cnts[S] = tuple(c)
        sizes[S] = sizes[prev] + 1
    # keep the cheapest subset per effect vector, grouped by parity pattern
    seen = {}
    for S in range(1 << n):
        key = cnts[S]
        if key not in seen or sizes[S] < seen[key]:
            seen[key] = sizes[S]
    options = {}
    for key, sz in seen.items():
        pat = tuple(x % 2 for x in key)
        options.setdefault(pat, []).append((key, sz))
    INF = float('inf')

    @lru_cache(maxsize=None)
    def f(t):
        if not any(t):
            return 0
        best = INF
        pat = tuple(x % 2 for x in t)
        for key, sz in options.get(pat, ()):
            if any(k > x for k, x in zip(key, t)):
                continue
            nt = tuple((x - k) // 2 for k, x in zip(key, t))
            r = f(nt)
            if r != INF and sz + 2 * r < best:
                best = sz + 2 * r
        return best

    return f(tuple(joltage))

def main():
    lines = [l.strip() for l in open(sys.argv[1]) if l.strip()]
    p1 = p2 = 0
    for line in lines:
        target, buttons, joltage = parse(line)
        p1 += part1(target, buttons)
        p2 += part2(len(joltage), buttons, joltage)
    print("part1:", p1)
    print("part2:", p2)

main()
