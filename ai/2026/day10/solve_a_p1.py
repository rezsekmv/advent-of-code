from collections import deque
data = open('input.txt').read().strip().split('\n\n')
total = 1
for reg in data:
    g = reg.split('\n')
    robots = []
    shelters = {}
    for y, r in enumerate(g):
        for x, c in enumerate(r):
            if c == '@':
                robots.append((y, x))
            elif c == 'S':
                shelters[(y, x)] = len(shelters)
    dists = []
    for s in robots:
        d = {s: 0}
        q = deque([s])
        while q:
            y, x = q.popleft()
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = y + dy, x + dx
                if 0 <= ny < len(g) and 0 <= nx < len(g[ny]) and g[ny][nx] != '#' and (ny, nx) not in d:
                    d[(ny, nx)] = d[(y, x)] + 1
                    q.append((ny, nx))
        dists.append([d.get(p) for p in shelters])
    dp = {0: 0}
    for row in dists:
        nd = {}
        for m, c in dp.items():
            for j, v in enumerate(row):
                if v is None or m >> j & 1:
                    continue
                nm = m | 1 << j
                nc = c + v
                if nm not in nd or nd[nm] > nc:
                    nd[nm] = nc
        dp = nd
    total *= min(dp.values())
print(total)
