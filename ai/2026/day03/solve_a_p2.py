g = [l.strip() for l in open("input.txt") if l.strip()]
pts = [(r, c) for r, row in enumerate(g) for c, ch in enumerate(row) if ch == '#']
S = set(pts)
cnt = 0
for a, b in pts:
    for c, d in pts:
        if (a, b) == (c, d):
            continue
        dx, dy = c - a, d - b
        if (a - dy, b + dx) in S and (c - dy, d + dx) in S:
            cnt += 1
print(cnt // 4)
