import sys
from math import prod
lines = open('input.txt').read().split('\n')
while lines and not lines[-1].strip():
    lines.pop()
w = max(map(len, lines))
lines = [l.ljust(w) for l in lines]
ops = lines[-1]
rows = lines[:-1]
# split into problems by all-space columns
groups = []
cur = []
for c in range(w):
    if all(r[c] == ' ' for r in lines):
        if cur: groups.append(cur); cur = []
    else:
        cur.append(c)
if cur: groups.append(cur)
p1 = p2 = 0
for g in groups:
    op = ops[g[0]]
    f = sum if op == '+' else prod
    nums = [int(r[g[0]:g[-1]+1]) for r in rows]
    p1 += f(nums)
    n2 = []
    for c in g:
        s = ''.join(r[c] for r in rows).strip()
        n2.append(int(s))
    p2 += f(n2)
print(p1)
print(p2)
