import sys
from collections import deque
P=[tuple(map(int,l.split(','))) for l in open(sys.argv[1]) if l.strip()]
n=len(P)
print(max((abs(a[0]-b[0])+1)*(abs(a[1]-b[1])+1) for i,a in enumerate(P) for b in P[i+1:]))
xs=sorted(set([x for x,y in P]+[x+1 for x,y in P]+[min(x for x,y in P)-1,max(x for x,y in P)+2]))
ys=sorted(set([y for x,y in P]+[y+1 for x,y in P]+[min(y for x,y in P)-1,max(y for x,y in P)+2]))
xi={v:i for i,v in enumerate(xs)}; yi={v:i for i,v in enumerate(ys)}
W,H=len(xs)-1,len(ys)-1
g=[[0]*H for _ in range(W)]
for k in range(n):
    (x1,y1),(x2,y2)=P[k],P[(k+1)%n]
    for i in range(xi[min(x1,x2)],xi[max(x1,x2)+1]):
        for j in range(yi[min(y1,y2)],yi[max(y1,y2)+1]):
            g[i][j]=1
out=[[0]*H for _ in range(W)]
q=deque([(0,0)]);out[0][0]=1
while q:
    i,j=q.popleft()
    for a,b in((i+1,j),(i-1,j),(i,j+1),(i,j-1)):
        if 0<=a<W and 0<=b<H and not out[a][b] and not g[a][b]:
            out[a][b]=1;q.append((a,b))
S=[[0]*(H+1) for _ in range(W+1)]
for i in range(W):
    for j in range(H):
        S[i+1][j+1]=S[i][j+1]+S[i+1][j]-S[i][j]+out[i][j]
best=0
for i,a in enumerate(P):
    for b in P[i+1:]:
        ar=(abs(a[0]-b[0])+1)*(abs(a[1]-b[1])+1)
        if ar<=best: continue
        x0,x1=xi[min(a[0],b[0])],xi[max(a[0],b[0])+1]
        y0,y1=yi[min(a[1],b[1])],yi[max(a[1],b[1])+1]
        if S[x1][y1]-S[x0][y1]-S[x1][y0]+S[x0][y0]==0: best=ar
print(best)
