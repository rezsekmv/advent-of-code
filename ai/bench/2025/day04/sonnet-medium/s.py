g=[list(l) for l in open('input.txt').read().split()]
R,C=len(g),len(g[0])
def rem():
    r=[]
    for i in range(R):
        for j in range(C):
            if g[i][j]=='@':
                n=sum(0<=i+a<R and 0<=j+b<C and g[i+a][j+b]=='@' for a in(-1,0,1) for b in(-1,0,1) if a or b)
                if n<4:r.append((i,j))
    return r
r=rem();print(len(r));t=0
while r:
    t+=len(r)
    for i,j in r:g[i][j]='.'
    r=rem()
print(t)
