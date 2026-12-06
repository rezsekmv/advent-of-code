from collections import deque
from math import isqrt
g = {}
for line in open("input.txt"):
    line = line.strip()
    if not line:
        continue
    a, b = line.split("-")
    a = int(a)
    for x in b.split(","):
        x = int(x)
        g.setdefault(a, set()).add(x)
        g.setdefault(x, set()).add(a)

def bfs(s):
    d = {s: 0}
    q = deque([s])
    while q:
        u = q.popleft()
        for v in g[u]:
            if v not in d:
                d[v] = d[u] + 1
                q.append(v)
    return d

n = isqrt(len(g))
corners = [v for v in g if len(g[v]) == 2]
c1 = corners[0]
d1 = bfs(c1)
c2 = [c for c in corners if d1[c] == n - 1][0]
d2 = bfs(c2)
loc = {}
for v in g:
    x = (d1[v] - d2[v] + n - 1) // 2
    loc[v] = (x, d1[v] - x)
T = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
for sw in (0, 1):
    for sx in (1, -1):
        for sy in (1, -1):
            def f(p):
                a, b = (p[1], p[0]) if sw else p
                return (sx * a, sy * b)
            p1 = f(loc[1])
            off = (T[1][0] - p1[0], T[1][1] - p1[1])
            ok = True
            for k in (2, 3):
                p = f(loc[k])
                if (p[0] + off[0], p[1] + off[1]) != T[k]:
                    ok = False
            if ok:
                p = f(loc[2026])
                print(f"{p[0]+off[0]},{p[1]+off[1]}")
                raise SystemExit
