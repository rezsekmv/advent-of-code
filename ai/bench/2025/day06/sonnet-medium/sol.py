import math
lines = open('input.txt').read().split('\n')
while lines and not lines[-1].strip():
    lines.pop()
w = max(map(len, lines))
lines = [l.ljust(w) for l in lines]
nums, ops = lines[:-1], lines[-1]
# split into blocks of columns separated by all-space columns
blocks = []
start = None
for c in range(w + 1):
    blank = c == w or all(l[c] == ' ' for l in lines)
    if blank:
        if start is not None:
            blocks.append((start, c))
            start = None
    elif start is None:
        start = c
p1 = p2 = 0
f = lambda op, v: sum(v) if op == '+' else math.prod(v)
for s, e in blocks:
    op = ops[s:e].strip()
    p1 += f(op, [int(l[s:e]) for l in nums])
    v = []
    for c in range(s, e):
        d = ''.join(l[c] for l in nums).strip()
        if d:
            v.append(int(d))
    p2 += f(op, v)
print(p1)
print(p2)
