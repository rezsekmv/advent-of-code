import re
from functools import lru_cache
p1=p2=0
for l in open('input.txt'):
    l=l.strip()
    if not l: continue
    pat=re.search(r'\[(.*?)\]',l).group(1)
    bs=[tuple(map(int,b.split(','))) for b in re.findall(r'\(([\d,]+)\)',l)]
    t=tuple(map(int,re.search(r'\{(.*?)\}',l).group(1).split(',')))
    n=len(t)
    subs=[]
    for m in range(1<<len(bs)):
        v=[0]*n;c=0
        for i,b in enumerate(bs):
            if m>>i&1:
                c+=1
                for j in b:v[j]+=1
        subs.append((c,tuple(v)))
    goal=tuple(1 if ch=='#' else 0 for ch in pat)
    p1+=min(c for c,v in subs if all(x%2==y for x,y in zip(v,goal)))
    by={}
    for c,v in subs: by.setdefault(tuple(x%2 for x in v),[]).append((c,v))
    @lru_cache(None)
    def f(t):
        if not any(t):return 0
        best=10**9
        for c,v in by.get(tuple(x%2 for x in t),[]):
            r=[a-b for a,b in zip(t,v)]
            if min(r)<0:continue
            best=min(best,c+2*f(tuple(x//2 for x in r)))
        return best
    p2+=f(t)
print(p1,p2)
