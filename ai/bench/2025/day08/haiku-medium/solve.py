import sys
from itertools import combinations

pts = [tuple(map(int, l.split(','))) for l in open('input.txt') if l.strip()]
n = len(pts)
edges = []
for i, j in combinations(range(n), 2):
    a, b = pts[i], pts[j]
    d = (a[0]-b[0])**2 + (a[1]-b[1])**2 + (a[2]-b[2])**2
    edges.append((d, i, j))
edges.sort()

parent = list(range(n))
size = [1]*n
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

# Part 1: first 1000 connections
for k in range(1000):
    _, i, j = edges[k]
    union(i, j)
roots = {find(x) for x in range(n)}
sizes = sorted((size[r] for r in roots), reverse=True)
print("PART1", sizes[0]*sizes[1]*sizes[2])

# Part 2: continue until one circuit
parent = list(range(n))
size = [1]*n
components = n
last = None
for d, i, j in edges:
    if union(i, j):
        components -= 1
        last = (i, j)
        if components == 1:
            break
print("PART2", pts[last[0]][0] * pts[last[1]][0])
