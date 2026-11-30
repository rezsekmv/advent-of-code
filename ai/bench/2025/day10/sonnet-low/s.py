import re,sys
from functools import lru_cache
p1=p2=0
for line in open('input.txt'):
    line=line.strip()
    if not line: continue
    L=re.search(r'\[(.*?)\]',line).group(1)
    B=[tuple(map(int,b.split(','))) for b in re.findall(r'\(([\d,]+)\)',line)]
    T=tuple(map(int,re.search(r'\{(.*?)\}',line).group(1).split(',')))
    n=len(T);m=len(B)
    subs=[]
    for mask in range(1<<m):
        e=[0]*n;c=0
        for i in range(m):
            if mask>>i&1:
                c+=1
                for j in B[i]:e[j]+=1
        subs.append((c,tuple(e)))
    goal=tuple(1 if ch=='#' else 0 for ch in L)
    p1+=min(c for c,e in subs if tuple(x&1 for x in e)==goal)
    by={}
    for c,e in subs: by.setdefault(tuple(x&1 for x in e),[]).append((c,e))
    @lru_cache(None)
    def f(t):
        if not any(t):return 0
        best=10**9
        for c,e in by.get(tuple(x&1 for x in t),[]):
            if all(a<=b for a,b in zip(e,t)):
                best=min(best,c+2*f(tuple((b-a)//2 for a,b in zip(e,t))))
        return best
    p2+=f(T)
print(p1,p2)
