from math import prod
L=open('input.txt').read().split('\n')
while L and not L[-1].strip(): L.pop()
w=max(map(len,L)); L=[l.ljust(w) for l in L]
nums,ops=L[:-1],L[-1]
groups=[];cur=[]
for c in range(w):
    if all(r[c]==' ' for r in L):
        groups.append(cur);cur=[]
    else: cur.append(c)
groups.append(cur)
p1=p2=0
f=lambda o,v: sum(v) if o=='+' else prod(v)
for g in groups:
    if not g: continue
    o=ops[g[0]]
    p1+=f(o,[int(r[g[0]:g[-1]+1]) for r in nums])
    p2+=f(o,[int(''.join(r[c] for r in nums)) for c in g])
print(p1,p2)
