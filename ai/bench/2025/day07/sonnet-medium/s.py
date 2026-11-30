g=open('input.txt').read().split('\n');g=[r for r in g if r]
w=len(g[0]);c={g[0].index('S'):1};sp=0
for r in g[1:]:
    n={}
    for x,v in c.items():
        if r[x]=='^':
            sp+=1
            for d in(x-1,x+1):
                if 0<=d<w:n[d]=n.get(d,0)+v
        else:n[x]=n.get(x,0)+v
    c=n
print(sp,sum(c.values()))
