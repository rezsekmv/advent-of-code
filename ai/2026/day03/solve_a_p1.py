g = [l.strip() for l in open("input.txt") if l.strip()]
n = len(g)
rows = [[i for i, ch in enumerate(r) if ch == '#'] for r in g]
cnt = 0
for r in range(n):
    p = rows[r]
    for i in range(len(p)):
        for j in range(i + 1, len(p)):
            d = p[j] - p[i]
            q = r + d
            if q < n and g[q][p[i]] == '#' and g[q][p[j]] == '#':
                cnt += 1
print(cnt)
