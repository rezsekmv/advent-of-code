import re,sys
from functools import lru_cache
from itertools import combinations
p1=p2=0
for line in open('input.txt'):
    L=re.search(r'\[(.*)\]',line).group(1)
    B=[tuple(map(int,b.split(','))) for b in re.findall(r'\(([\d,]*)\)',line)]
    J=tuple(map(int,re.search(r'\{(.*)\}',line).group(1).split(',')))
    n=len(J);m=len(B)
    subs={}
    for k in range(m+1):
        for c in combinations(range(m),k):
            e=[0]*n
            for i in c:
                for j in B[i]: e[j]+=1
            par=tuple(x&1 for x in e)
            subs.setdefault(par,[]).append((k,tuple(e)))
    tgt=tuple(1 if ch=='#' else 0 for ch in L)
    p1+=min(k for k,e in subs.get(tgt,[]))
    INF=float('inf')
    @lru_cache(None)
    def f(t):
        if not any(t): return 0
        best=INF
        for k,e in subs.get(tuple(x&1 for x in t),[]):
            if all(a>=b for a,b in zip(t,e)):
                r=f(tuple((a-b)//2 for a,b in zip(t,e)))
                if k+2*r<best: best=k+2*r
        return best
    p2+=f(J)
print(p1,p2)
