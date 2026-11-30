import sys, math
from functools import lru_cache
sys.setrecursionlimit(100000)
g={}
for l in open('input.txt'):
    a,b=l.split(':'); g[a.strip()]=b.split()
@lru_cache(None)
def f(n,t):
    if n==t: return 1
    return sum(f(m,t) for m in g.get(n,[]))
print(f('you','out'))
p=lambda *s: math.prod(f(s[i],s[i+1]) for i in range(len(s)-1))
print(p('svr','dac','fft','out')+p('svr','fft','dac','out'))
