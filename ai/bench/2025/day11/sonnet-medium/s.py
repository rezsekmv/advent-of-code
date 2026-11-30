from functools import lru_cache
g={}
for l in open('input.txt'):
    a,b=l.split(':');g[a.strip()]=b.split()
@lru_cache(None)
def f(n,d,t):
    if n=='out': return int(d and t)
    d=d or n=='dac';t=t or n=='fft'
    return sum(f(m,d,t) for m in g.get(n,[]))
print(f('you',True,True),f('svr',False,False))
