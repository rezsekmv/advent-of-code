g=open('input.txt').read().split()
w=len(g[0]);s=g[0].index('S')
c={s:1};sp=0
for r in g[1:]:
    n={}
    for x,v in c.items():
        if r[x]=='^':
            sp+=1
            for y in(x-1,x+1):
                if 0<=y<w:n[y]=n.get(y,0)+v
        else:n[x]=n.get(x,0)+v
    c=n
print(sp,sum(c.values()))
