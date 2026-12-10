from collections import deque
data = open('input.txt').read().strip().split('\n\n')
total = 1
for reg in data:
    g = reg.split('\n')
    W = len(g[0])
    flat = ''.join(g)
    openc = [c != '#' for c in flat]
    start = tuple(sorted(i for i, c in enumerate(flat) if c == '@'))
    sh = frozenset(i for i, c in enumerate(flat) if c == 'S')
    dirs = [(W, True), (-W, False), (1, True), (-1, False)]
    seen = {start}
    q = deque([(start, 0)])
    ans = None
    while q:
        s, d = q.popleft()
        if all(p in sh for p in s):
            ans = d
            break
        for dm, rev in dirs:
            occ = set(s)
            order = reversed(s) if rev else s
            for p in order:
                t = p + dm
                if openc[t] and t not in occ:
                    occ.remove(p)
                    occ.add(t)
            ns = tuple(sorted(occ))
            if ns not in seen:
                seen.add(ns)
                q.append((ns, d + 1))
    total *= ans
print(total)
