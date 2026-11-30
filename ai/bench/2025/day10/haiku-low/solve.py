import re
import sys
from fractions import Fraction


def parse(path):
    machines = []
    for line in open(path):
        line = line.strip()
        if not line:
            continue
        lights = re.search(r"\[([.#]+)\]", line).group(1)
        buttons = [tuple(int(x) for x in g.split(",")) for g in re.findall(r"\(([\d,]+)\)", line)]
        joltage = tuple(int(x) for x in re.search(r"\{([\d,]+)\}", line).group(1).split(","))
        machines.append((lights, buttons, joltage))
    return machines


def part1(lights, buttons):
    n = len(lights)
    target = 0
    for i, ch in enumerate(lights):
        if ch == "#":
            target |= 1 << i
    masks = []
    for b in buttons:
        m = 0
        for i in b:
            m |= 1 << i
        masks.append(m)
    best = None
    nb = len(masks)
    for s in range(1 << nb):
        x = 0
        cnt = 0
        for j in range(nb):
            if s >> j & 1:
                x ^= masks[j]
                cnt += 1
        if x == target and (best is None or cnt < best):
            best = cnt
    return best


def part2(buttons, target):
    nc = len(target)
    nb = len(buttons)
    M = [[Fraction(0)] * (nb + 1) for _ in range(nc)]
    for j, b in enumerate(buttons):
        for c in b:
            M[c][j] = Fraction(1)
    for c in range(nc):
        M[c][nb] = Fraction(target[c])

    pivcols = []
    r = 0
    for col in range(nb):
        if r == nc:
            break
        piv = next((i for i in range(r, nc) if M[i][col] != 0), None)
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][col]
        M[r] = [x / pv for x in M[r]]
        for i in range(nc):
            if i != r and M[i][col] != 0:
                f = M[i][col]
                M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        pivcols.append(col)
        r += 1

    # rows beyond rank must be consistent (0 = 0)
    for i in range(r, nc):
        assert M[i][nb] == 0, "inconsistent system"

    free = [j for j in range(nb) if j not in pivcols]
    ub = [min(target[c] for c in b) for b in buttons]

    # pivot row k: x_{pivcols[k]} = rhs[k] - sum_f coef[k][f] * x_f
    rhs = [M[k][nb] for k in range(r)]
    coef = [[M[k][f] for f in free] for k in range(r)]

    best = [None]
    nf = len(free)
    x_free = [0] * nf

    def leaf(fsum):
        total = fsum
        xs = {}
        for k in range(r):
            val = rhs[k]
            row = coef[k]
            for idx in range(nf):
                if x_free[idx]:
                    val -= row[idx] * x_free[idx]
            if val.denominator != 1 or val < 0:
                return
            v = int(val)
            pc = pivcols[k]
            if v > ub[pc]:
                return
            total += v
            if best[0] is not None and total >= best[0]:
                return
        if best[0] is None or total < best[0]:
            best[0] = total

    def dfs(idx, fsum):
        if best[0] is not None and fsum >= best[0]:
            return
        if idx == nf:
            leaf(fsum)
            return
        f = free[idx]
        for v in range(ub[f] + 1):
            x_free[idx] = v
            dfs(idx + 1, fsum + v)
        x_free[idx] = 0

    dfs(0, 0)
    return best[0]


def main():
    machines = parse("input.txt")
    p1 = 0
    p2 = 0
    for lights, buttons, joltage in machines:
        a = part1(lights, buttons)
        b = part2(buttons, joltage)
        if a is None or b is None:
            print("no solution", lights, buttons, joltage, file=sys.stderr)
            return
        p1 += a
        p2 += b
    print("part1", p1)
    print("part2", p2)


if __name__ == "__main__":
    main()
