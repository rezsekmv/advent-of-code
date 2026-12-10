import heapq
from collections import deque

def comp(grid, r0, c0):
    idx = {}
    order = []
    dq = deque([(r0, c0)])
    idx[(r0, c0)] = 0
    order.append((r0, c0))
    while dq:
        r, c = dq.popleft()
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < len(grid) and 0 <= nc < len(grid[nr]) and grid[nr][nc] != '#' and (nr, nc) not in idx:
                idx[(nr, nc)] = len(order)
                order.append((nr, nc))
                dq.append((nr, nc))
    n = len(order)
    trans = [[0] * n for _ in range(4)]
    for i, (r, c) in enumerate(order):
        for d, (dr, dc) in enumerate(((-1, 0), (1, 0), (0, -1), (0, 1))):
            p = (r + dr, c + dc)
            trans[d][i] = idx.get(p, i)
    goal = [grid[r][c] == 'S' for (r, c) in order]
    return (n, trans, goal, 0)

def bfs2(A, B):
    na, ta, ga, sa = A
    nb, tb, gb, sb = B
    seen = bytearray(na * nb)
    s = sa * nb + sb
    seen[s] = 1
    fr = [s]
    depth = 0
    while fr:
        nxt = []
        for s in fr:
            a, b = divmod(s, nb)
            if ga[a] and gb[b]:
                return depth
            for d in range(4):
                t = ta[d][a] * nb + tb[d][b]
                if not seen[t]:
                    seen[t] = 1
                    nxt.append(t)
        fr = nxt
        depth += 1
    return None

def revpair(A, B):
    na, ta, ga, _ = A
    nb, tb, gb, _ = B
    preA = [[[] for _ in range(na)] for _ in range(4)]
    preB = [[[] for _ in range(nb)] for _ in range(4)]
    for d in range(4):
        for i in range(na):
            preA[d][ta[d][i]].append(i)
        for i in range(nb):
            preB[d][tb[d][i]].append(i)
    INF = 10 ** 9
    dist = [INF] * (na * nb)
    fr = []
    for a in range(na):
        if ga[a]:
            for b in range(nb):
                if gb[b]:
                    dist[a * nb + b] = 0
                    fr.append(a * nb + b)
    depth = 0
    while fr:
        depth += 1
        nxt = []
        for s in fr:
            a, b = divmod(s, nb)
            for d in range(4):
                pb = preB[d][b]
                for x in preA[d][a]:
                    base = x * nb
                    for y in pb:
                        t = base + y
                        if dist[t] == INF:
                            dist[t] = depth
                            nxt.append(t)
        fr = nxt
    return dist

def solve(grid):
    robots = [(r, c) for r in range(len(grid)) for c in range(len(grid[r])) if grid[r][c] == '@']
    C = [comp(grid, r, c) for r, c in robots]
    k = len(C)
    if k == 1:
        C.append((1, [[0]] * 4, [True], 0))
        k = 2
    if k == 2:
        return bfs2(C[0], C[1])
    INF = 10 ** 9
    pairs = []
    for i in range(k):
        for j in range(i + 1, k):
            pairs.append((i, j, C[j][0], revpair(C[i], C[j])))
    def h(st):
        m = 0
        for i, j, nb, D in pairs:
            v = D[st[i] * nb + st[j]]
            if v > m:
                m = v
                if m >= INF:
                    return INF
        return m
    trans = [c[1] for c in C]
    goals = [c[2] for c in C]
    start = tuple(0 for _ in range(k))
    g = {start: 0}
    h0 = h(start)
    heap = [(h0, 0, start)]
    while heap:
        f, gc, st = heapq.heappop(heap)
        if g.get(st, INF) < gc:
            continue
        if all(goals[r][st[r]] for r in range(k)):
            return gc
        ng = gc + 1
        for d in range(4):
            ns = tuple(trans[r][d][st[r]] for r in range(k))
            if ng < g.get(ns, INF):
                hv = h(ns)
                if hv >= INF:
                    continue
                g[ns] = ng
                heapq.heappush(heap, (ng + hv, ng, ns))
    return None

text = open('input.txt').read()
blocks = [b for b in text.replace('\r', '').split('\n\n') if b.strip()]
prod = 1
for b in blocks:
    grid = [l for l in b.split('\n') if l.strip()]
    prod *= solve(grid)
print(prod)
