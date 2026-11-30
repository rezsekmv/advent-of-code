import sys
P=[tuple(map(int,l.split(','))) for l in open('input.txt').read().split()]
n=len(P)
print(max((abs(a[0]-b[0])+1)*(abs(a[1]-b[1])+1) for i,a in enumerate(P) for b in P[i+1:]))
xs=sorted(set(p[0] for p in P)); ys=sorted(set(p[1] for p in P))
xi={x:2*i for i,x in enumerate(xs)}; yi={y:2*i for i,y in enumerate(ys)}
W=2*len(xs)+1;H=2*len(ys)+1
g=[[0]*(H+2) for _ in range(W+2)]
for k in range(n):
    a=P[k];b=P[(k+1)%n]
    x1,x2=sorted((xi[a[0]]+1,xi[b[0]]+1));y1,y2=sorted((yi[a[1]]+1,yi[b[1]]+1))
    for x in range(x1,x2+1):
        for y in range(y1,y2+1): g[x][y]=1
from collections import deque
q=deque([(0,0)]);g[0][0]=2
while q:
    x,y=q.popleft()
    for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
        a,b=x+dx,y+dy
        if 0<=a<W+2 and 0<=b<H+2 and g[a][b]==0: g[a][b]=2;q.append((a,b))
S=[[0]*(H+3) for _ in range(W+3)]
for x in range(W+2):
    for y in range(H+2):
        S[x+1][y+1]=S[x][y+1]+S[x+1][y]-S[x][y]+(g[x][y]==2)
best=0
for i in range(n):
    a=P[i]
    for j in range(i+1,n):
        b=P[j]
        ar=(abs(a[0]-b[0])+1)*(abs(a[1]-b[1])+1)
        if ar<=best: continue
        x1,x2=sorted((xi[a[0]]+1,xi[b[0]]+1));y1,y2=sorted((yi[a[1]]+1,yi[b[1]]+1))
        if S[x2+1][y2+1]-S[x1][y2+1]-S[x2+1][y1]+S[x1][y1]==0: best=ar
print(best)
