g=[list(l) for l in open('input.txt').read().split()]
R,C=len(g),len(g[0])
def acc():
    r=[]
    for i in range(R):
        for j in range(C):
            if g[i][j]=='@':
                n=sum(1 for a in(-1,0,1) for b in(-1,0,1) if (a or b) and 0<=i+a<R and 0<=j+b<C and g[i+a][j+b]=='@')
                if n<4:r.append((i,j))
    return r
p1=len(acc());t=0
while True:
    r=acc()
    if not r:break
    t+=len(r)
    for i,j in r:g[i][j]='.'
print(p1,t)
