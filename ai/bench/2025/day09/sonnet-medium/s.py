from collections import deque
P=[tuple(map(int,l.split(','))) for l in open('input.txt') if l.strip()]
print(max((abs(a[0]-b[0])+1)*(abs(a[1]-b[1])+1) for a in P for b in P))
xs=sorted({p[0] for p in P});ys=sorted({p[1] for p in P})
xi={v:2*i+1 for i,v in enumerate(xs)};yi={v:2*i+1 for i,v in enumerate(ys)}
W=2*len(xs)+3;H=2*len(ys)+3
g=[[0]*H for _ in range(W)]
n=len(P)
for k in range(n):
    a=P[k];b=P[(k+1)%n]
    x1,x2=sorted((xi[a[0]],xi[b[0]]));y1,y2=sorted((yi[a[1]],yi[b[1]]))
    for x in range(x1,x2+1):
        for y in range(y1,y2+1):g[x][y]=1
q=deque([(0,0)]);g[0][0]=2
while q:
    x,y=q.popleft()
    for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
        u,v=x+dx,y+dy
        if 0<=u<W and 0<=v<H and g[u][v]==0:
            g[u][v]=2;q.append((u,v))
S=[[0]*(H+1) for _ in range(W+1)]
for x in range(W):
    for y in range(H):
        S[x+1][y+1]=S[x][y+1]+S[x+1][y]-S[x][y]+(g[x][y]==2)
best=0
for i in range(n):
    a=P[i]
    for j in range(i):
        b=P[j]
        ar=(abs(a[0]-b[0])+1)*(abs(a[1]-b[1])+1)
        if ar<=best:continue
        x1,x2=sorted((xi[a[0]],xi[b[0]]));y1,y2=sorted((yi[a[1]],yi[b[1]]))
        if S[x2+1][y2+1]-S[x1][y2+1]-S[x2+1][y1]+S[x1][y1]==0:best=ar
print(best)
