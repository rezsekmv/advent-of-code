g=[list(l) for l in open('input.txt').read().split()]
H=len(g);W=len(g[0])
def acc():
    r=[]
    for i in range(H):
        for j in range(W):
            if g[i][j]=='@' and sum(0<=i+a<H and 0<=j+b<W and g[i+a][j+b]=='@' for a in(-1,0,1) for b in(-1,0,1) if a or b)<4:r.append((i,j))
    return r
r=acc();print(len(r))
t=0
while r:
    t+=len(r)
    for i,j in r:g[i][j]='.'
    r=acc()
print(t)
