import sys
from functools import lru_cache
sys.setrecursionlimit(100000)
g={}
for l in open('input.txt'):
    a,b=l.split(':');g[a.strip()]=b.split()
@lru_cache(None)
def c(n,t):
    if n==t:return 1
    return sum(c(m,t) for m in g.get(n,[]))
print(c('you','out'))
print(c('svr','dac')*c('dac','fft')*c('fft','out')+c('svr','fft')*c('fft','dac')*c('dac','out'))
