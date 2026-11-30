import sys, math

pts = []
with open("input.txt") as f:
    for line in f:
        line = line.strip()
        if line:
            pts.append(tuple(map(int, line.split(","))))
n = len(pts)

pairs = []
for i in range(n):
    xi, yi, zi = pts[i]
    for j in range(i + 1, n):
        xj, yj, zj = pts[j]
        d = (xi - xj) ** 2 + (yi - yj) ** 2 + (zi - zj) ** 2
        pairs.append((d, i, j))
pairs.sort()

parent = list(range(n))
size = [1] * n

def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x

def union(a, b):
    ra, rb = find(a), find(b)
    if ra == rb:
        return False
    if size[ra] < size[rb]:
        ra, rb = rb, ra
    parent[rb] = ra
    size[ra] += size[rb]
    return True

# Part 1: first 1000 pairs (attempts count even if already connected)
for d, i, j in pairs[:1000]:
    union(i, j)
roots = {}
for x in range(n):
    r = find(x)
    roots[r] = size[r]
top3 = sorted(roots.values(), reverse=True)[:3]
print("PART1", math.prod(top3))

# Part 2: continue until one circuit
parent = list(range(n))
size = [1] * n
circuits = n
ans2 = None
for d, i, j in pairs:
    if union(i, j):
        circuits -= 1
        if circuits == 1:
            ans2 = pts[i][0] * pts[j][0]
            break
print("PART2", ans2)
