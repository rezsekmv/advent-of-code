g=[list(l) for l in open('input.txt').read().split()]
R,C=len(g),len(g[0])
def acc():
    out=[]
    for r in range(R):
        for c in range(C):
            if g[r][c]=='@':
                n=sum(0<=r+a<R and 0<=c+b<C and g[r+a][c+b]=='@' for a in(-1,0,1) for b in(-1,0,1) if a or b)
                if n<4:out.append((r,c))
    return out
print(len(acc()))
t=0
while 1:
    a=acc()
    if not a:break
    t+=len(a)
    for r,c in a:g[r][c]='.'
print(t)
