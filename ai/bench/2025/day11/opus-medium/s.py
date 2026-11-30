import sys
from functools import lru_cache
sys.setrecursionlimit(100000)
g={}
for l in open('input.txt'):
    if ':' in l:
        a,b=l.split(':'); g[a.strip()]=b.split()
@lru_cache(None)
def f(n,t):
    if n==t: return 1
    return sum(f(m,t) for m in g.get(n,[]))
print(f('you','out'))
p=f
print(p('svr','dac')*p('dac','fft')*p('fft','out')+p('svr','fft')*p('fft','dac')*p('dac','out'))
