from collections import deque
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
best = None
bn = None
for s in g:
    d = {s: 0}
    q = deque([s])
    m = 0
    while q:
        u = q.popleft()
        for v in g[u]:
            if v not in d:
                d[v] = d[u] + 1
                m = d[v]
                q.append(v)
    if best is None or m < best:
        best = m
        bn = s
print(bn)
