from collections import Counter
g = open('input.txt').read().split()
c = Counter({g[0].index('S'): 1})
sp = 0
for r in g[1:]:
    n = Counter()
    for x, v in c.items():
        if r[x] == '^':
            sp += 1
            n[x-1] += v
            n[x+1] += v
        else:
            n[x] += v
    c = n
print(sp, sum(c.values()))
