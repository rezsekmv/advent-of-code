g=[list(l) for l in open('input.txt').read().split()]
R,C=len(g),len(g[0])
def acc():
    out=[]
    for r in range(R):
        for c in range(C):
            if g[r][c]!='@':continue
            n=sum(1 for dr in(-1,0,1) for dc in(-1,0,1) if (dr or dc) and 0<=r+dr<R and 0<=c+dc<C and g[r+dr][c+dc]=='@')
            if n<4: out.append((r,c))
    return out
a=acc();print(len(a))
t=0
while a:
    t+=len(a)
    for r,c in a:g[r][c]='.'
    a=acc()
print(t)
