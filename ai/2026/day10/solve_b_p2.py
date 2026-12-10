from collections import deque
blocks=open("input.txt").read().strip().split("\n\n")
ans=1
D=[(-1,0),(1,0),(0,-1),(0,1)]
for b in blocks:
    g=b.split("\n")
    H=len(g);W=len(g[0])
    rob=[];sh=set()
    for r in range(H):
        for c in range(W):
            if g[r][c]=='@':rob.append(r*W+c)
            if g[r][c]=='S':sh.add(r*W+c)
    mv=[]
    for dr,dc in D:
        t={}
        for r in range(H):
            for c in range(W):
                if g[r][c]!='#':
                    nr,nc=r+dr,c+dc
                    t[r*W+c]=nr*W+nc if 0<=nr<H and 0<=nc<W and g[nr][nc]!='#' else r*W+c
        mv.append(t)
    s=tuple(rob)
    dist={s:0};q=deque([s]);res=None
    while q:
        u=q.popleft()
        if all(x in sh for x in u):res=dist[u];break
        d=dist[u]+1
        for t in mv:
            v=tuple(t[x] for x in u)
            if v not in dist:
                dist[v]=d;q.append(v)
    ans*=res
print(ans)
