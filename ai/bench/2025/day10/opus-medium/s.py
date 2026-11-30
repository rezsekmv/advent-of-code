import re,sys
from functools import lru_cache
p1=p2=0
for line in open('input.txt'):
    if not line.strip(): continue
    lights=re.search(r'\[(.*)\]',line).group(1)
    btns=[tuple(map(int,b.split(','))) for b in re.findall(r'\(([\d,]*)\)',line)]
    jolt=tuple(map(int,re.search(r'\{(.*)\}',line).group(1).split(',')))
    n=len(jolt); m=len(btns)
    by_par={}
    for mask in range(1<<m):
        v=[0]*n
        for i in range(m):
            if mask>>i&1:
                for j in btns[i]: v[j]+=1
        par=tuple(x&1 for x in v)
        by_par.setdefault(par,[]).append((bin(mask).count('1'),tuple(v)))
    lp=tuple(1 if c=='#' else 0 for c in lights)
    p1+=min(c for c,_ in by_par[lp])
    @lru_cache(None)
    def f(t):
        if not any(t): return 0
        par=tuple(x&1 for x in t)
        best=10**18
        for c,v in by_par.get(par,()):
            if all(a>=b for a,b in zip(t,v)):
                r=f(tuple((a-b)//2 for a,b in zip(t,v)))
                if c+2*r<best: best=c+2*r
        return best
    p2+=f(jolt)
print(p1,p2)
