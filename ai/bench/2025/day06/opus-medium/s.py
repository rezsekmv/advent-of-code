import math,sys
L=open(sys.argv[1]).read().split('\n')
L=[l for l in L if l.strip()]
W=max(map(len,L)); L=[l.ljust(W) for l in L]
rows,ops=L[:-1],L[-1]
blank=[all(r[c]==' ' for r in L) for c in range(W)]
groups=[];cur=[]
for c in range(W):
    if blank[c]:
        if cur: groups.append(cur);cur=[]
    else: cur.append(c)
if cur: groups.append(cur)
p1=p2=0
for g in groups:
    op=''.join(ops[c] for c in g).strip()
    f=sum if op=='+' else math.prod
    a=[int(r[g[0]:g[-1]+1]) for r in rows if r[g[0]:g[-1]+1].strip()]
    b=[int(''.join(r[c] for r in rows)) for c in g if ''.join(r[c] for r in rows).strip()]
    p1+=f(a);p2+=f(b)
print(p1,p2)
