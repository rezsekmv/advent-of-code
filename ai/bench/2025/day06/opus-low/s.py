L=open('input.txt').read().split('\n')
L=[l for l in L if l.strip()]
W=max(map(len,L));L=[l.ljust(W) for l in L]
rows,ops=L[:-1],L[-1]
blank=[all(r[c]==' ' for r in L) for c in range(W)]
groups=[];cur=[]
for c in range(W):
    if blank[c]:
        if cur:groups.append(cur);cur=[]
    else:cur.append(c)
if cur:groups.append(cur)
p1=p2=0
from math import prod
for g in groups:
    op=ops[g[0]:g[-1]+1].strip()
    f=sum if op=='+' else prod
    n1=[int(r[g[0]:g[-1]+1]) for r in rows]
    n2=[int(''.join(r[c] for r in rows)) for c in g]
    p1+=f(n1);p2+=f(n2)
print(p1);print(p2)
