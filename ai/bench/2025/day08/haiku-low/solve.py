import sys
from math import prod

pts = [tuple(map(int, l.split(","))) for l in open("input.txt") if l.strip()]
n = len(pts)

edges = []
for i in range(n):
    xi, yi, zi = pts[i]
    for j in range(i + 1, n):
        xj, yj, zj = pts[j]
        edges.append(((xi - xj) ** 2 + (yi - yj) ** 2 + (zi - zj) ** 2, i, j))
edges.sort()

parent = list(range(n))
size = [1] * n


def find(a):
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a


def union(a, b):
    ra, rb = find(a), find(b)
    if ra == rb:
        return False
    if size[ra] < size[rb]:
        ra, rb = rb, ra
    parent[rb] = ra
    size[ra] += size[rb]
    return True


circuits = n
part1 = None
last = None
for k, (_, i, j) in enumerate(edges):
    if k == 1000:
        sizes = sorted((size[r] for r in range(n) if find(r) == r), reverse=True)
        part1 = prod(sizes[:3])
    if union(i, j):
        circuits -= 1
        last = (i, j)
        if circuits == 1:
            break

part2 = pts[last[0]][0] * pts[last[1]][0]
print("part1", part1)
print("part2", part2)
