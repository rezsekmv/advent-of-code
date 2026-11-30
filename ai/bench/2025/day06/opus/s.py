import sys,math
L=open('input.txt').read().split('\n')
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
    p1+=f(int(''.join(r[c] for c in g)) for r in rows)
    p2+=f(int(''.join(r[c] for r in rows)) for c in g)
print(p1);print(p2)
