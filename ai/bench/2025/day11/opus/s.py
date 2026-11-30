import sys, math
from functools import lru_cache
sys.setrecursionlimit(100000)
g={}
for l in open('input.txt'):
    if ':' in l:
        a,b=l.split(':');g[a.strip()]=b.split()
@lru_cache(None)
def c(u,t):
    if u==t: return 1
    return sum(c(v,t) for v in g.get(u,[]))
print(c('you','out'))
p=lambda *n: math.prod(c(n[i],n[i+1]) for i in range(len(n)-1))
print(p('svr','dac','fft','out')+p('svr','fft','dac','out'))
