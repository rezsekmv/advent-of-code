import itertools
lines = open('input.txt').read().splitlines()
defs = []
for l in lines:
    t = l.split()
    n = t[0]
    if t[2] == 'at':
        x, y = map(int, t[3].split(','))
        defs.append((n, 'a', (x, y)))
    elif t[2] == 'between':
        defs.append((n, 'b', (t[3], t[5])))
    else:
        dx, dy = map(int, t[2].split(','))
        defs.append((n, 'r', (dx, dy, t[4])))
vals = {}
changed = True
while changed:
    changed = False
    for n, k, d in defs:
        new = set()
        if k == 'a':
            new.add(d)
        elif k == 'b':
            for p in vals.get(d[0], ()):
                for q in vals.get(d[1], ()):
                    sx = p[0] + q[0]
                    sy = p[1] + q[1]
                    if sx % 2 == 0 and sy % 2 == 0:
                        new.add((sx // 2, sy // 2))
        else:
            for p in vals.get(d[2], ()):
                new.add((p[0] + d[0], p[1] + d[1]))
        cur = vals.setdefault(n, set())
        if not new <= cur:
            cur |= new
            changed = True
r = sorted(vals['X'])
print("%d,%d" % r[0])
