import re
ins = []
for line in open("input.txt"):
    line = line.strip()
    if not line:
        continue
    m = re.match(r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$", line)
    a, s, op, y = m.groups()
    ins.append((a, s, op, None if y is None else int(y)))

def inverse(targets):
    # targets: list of disjoint intervals (lo, hi) inclusive, hi may be None-free ints
    pass

INF = float('inf')
ivs = [(2026, 2026)]

def inter(a, b):
    lo = max(a[0], b[0]); hi = min(a[1], b[1])
    return (lo, hi) if lo <= hi else None

for a, s, op, y in reversed(ins):
    new = []
    if op == "<":
        cond = (-INF, y - 1)
    elif op == ">":
        cond = (y + 1, INF)
    else:
        cond = (-INF, INF)
    if a is not None:
        k = int(a)
        f = lambda x: x + k
        finv = lambda v: v - k
        img = lambda lo, hi: (lo + k, hi + k)
    else:
        k = int(s)
        img = lambda lo, hi: (k - hi, k - lo)
    if a is not None:
        k = int(a)
        def tr(lo, hi): return (lo + k, hi + k)
        def pre(lo, hi): return (lo - k, hi - k)
    else:
        k = int(s)
        def tr(lo, hi): return (k - hi, k - lo)
        def pre(lo, hi): return (k - hi, k - lo)
    for iv in ivs:
        # not executed: x in cond complement, x in iv
        if op:
            if op == "<":
                nc = (y, INF)
            else:
                nc = (-INF, y)
            r = inter(iv, nc)
            if r:
                new.append(r)
        # executed: x in cond, f(x) in iv
        p = pre(*iv)
        r = inter(p, cond)
        if r:
            new.append(r)
    new.sort()
    merged = []
    for lo, hi in new:
        if merged and lo <= merged[-1][1] + 1:
            if hi > merged[-1][1]:
                merged[-1] = (merged[-1][0], hi)
        else:
            merged.append((lo, hi))
    ivs = merged
print(sum(hi - lo + 1 for lo, hi in ivs))
