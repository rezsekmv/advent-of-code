import sys
from collections import deque

def load(path):
    pts = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                x, y = line.split(",")
                pts.append((int(x), int(y)))
    return pts

def part1(pts):
    best = 0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        for j in range(i + 1, n):
            x2, y2 = pts[j]
            a = (abs(x1 - x2) + 1) * (abs(y1 - y2) + 1)
            if a > best:
                best = a
    return best

def part2(pts):
    xs = sorted(set(x for x, _ in pts))
    ys = sorted(set(y for _, y in pts))
    xi = {v: i for i, v in enumerate(xs)}
    yi = {v: i for i, v in enumerate(ys)}
    W = 2 * len(xs) - 1
    H = 2 * len(ys) - 1

    # doubled-grid coords: even index = coordinate line, odd = open gap
    cp = [(2 * xi[x], 2 * yi[y]) for x, y in pts]

    blocked = bytearray(W * H)
    n = len(cp)
    for k in range(n):
        c1, r1 = cp[k]
        c2, r2 = cp[(k + 1) % n]
        for c in range(min(c1, c2), max(c1, c2) + 1):
            for r in range(min(r1, r2), max(r1, r2) + 1):
                blocked[r * W + c] = 1

    outside = bytearray(W * H)
    dq = deque()
    for c in range(W):
        for r in (0, H - 1):
            i = r * W + c
            if not blocked[i] and not outside[i]:
                outside[i] = 1
                dq.append(i)
    for r in range(H):
        for c in (0, W - 1):
            i = r * W + c
            if not blocked[i] and not outside[i]:
                outside[i] = 1
                dq.append(i)
    while dq:
        i = dq.popleft()
        r, c = divmod(i, W)
        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= nr < H and 0 <= nc < W:
                j = nr * W + nc
                if not blocked[j] and not outside[j]:
                    outside[j] = 1
                    dq.append(j)

    # 2D prefix sums of bad (outside) cells
    P = [[0] * (W + 1) for _ in range(H + 1)]
    for r in range(H):
        row = outside[r * W:(r + 1) * W]
        acc = 0
        prev = P[r]
        cur = P[r + 1]
        for c in range(W):
            acc += row[c]
            cur[c + 1] = prev[c + 1] + acc

    best = 0
    for i in range(n):
        ca, ra = cp[i]
        xa, ya = pts[i]
        for j in range(i + 1, n):
            cb, rb = cp[j]
            xb, yb = pts[j]
            area = (abs(xa - xb) + 1) * (abs(ya - yb) + 1)
            if area <= best:
                continue
            c1, c2 = min(ca, cb), max(ca, cb)
            r1, r2 = min(ra, rb), max(ra, rb)
            s = P[r2 + 1][c2 + 1] - P[r1][c2 + 1] - P[r2 + 1][c1] + P[r1][c1]
            if s == 0:
                best = area
    return best

if __name__ == "__main__":
    pts = load(sys.argv[1] if len(sys.argv) > 1 else "input.txt")
    print("part1", part1(pts))
    print("part2", part2(pts))
