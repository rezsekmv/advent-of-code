import heapq
L=open("input.txt").read().split("\n")
rooms={};i=0
while i<len(L):
    s=L[i].strip()
    if s.startswith("Room"):
        nm=s.split('"')[1];i+=1
        while not L[i].strip():i+=1
        rec=[]
        while i<len(L) and L[i].strip():rec.append(L[i].strip());i+=1
        while not L[i].strip():i+=1
        mun=[]
        while i<len(L) and L[i].strip():mun.append(L[i].strip());i+=1
        rooms[nm]=(rec,mun)
    else:i+=1
N=len(next(iter(rooms.values()))[0])
INF=float('inf')
def bfsm(g):
    n=len(g)
    d=[(0,g[0].index('.')),(([r[-1] for r in g]).index('.'),n-1),(n-1,g[-1].index('.')),(([r[0] for r in g]).index('.'),0)]
    M=[]
    for s in d:
        dist={s:0};q=[s]
        for p in q:
            for dr,dc in((1,0),(-1,0),(0,1),(0,-1)):
                a,b=p[0]+dr,p[1]+dc
                if 0<=a<n and 0<=b<n and g[a][b]=='.' and (a,b) not in dist:
                    dist[(a,b)]=dist[p]+1;q.append((a,b))
        M.append([dist.get(e,INF) for e in d])
    return M
cur={k:bfsm(v[1]) for k,v in rooms.items()}
DR=[(-1,0),(0,1),(1,0),(0,-1)]
def solve(grid,mat,srcs,tg):
    dist={};pq=[(0,s) for s in srcs]
    for s in srcs:dist[s]=0
    res=[INF]*4
    while pq:
        dd,(r,c,k)=heapq.heappop(pq)
        if dist.get((r,c,k),INF)<dd:continue
        if tg is None:
            pass
        elif (r,c,k) in tg:return dd
        m=mat[grid[r][c]][k]
        for e in range(4):
            if e!=k and m[e]<INF:
                nd=dd+m[e];key=(r,c,e)
                if nd<dist.get(key,INF):dist[key]=nd;heapq.heappush(pq,(nd,key))
        a,b=r+DR[k][0],c+DR[k][1]
        if 0<=a<N and 0<=b<N:
            key=(a,b,(k+2)%4);nd=dd+1
            if nd<dist.get(key,INF):dist[key]=nd;heapq.heappush(pq,(nd,key))
    return dist
h=N//2
pos=[(0,h,0),(h,N-1,1),(N-1,h,2),(h,0,3)]
for lv in range(8):
    nw={}
    for t,(rec,_) in rooms.items():
        M=[]
        for s in pos:
            dist=solve(rec,cur,[s],None)
            M.append([dist.get(e,INF) for e in pos])
        nw[t]=M
    cur=nw
g=rooms["T"][0]
print(solve(g,cur,[(r,0,3) for r in range(N)],set((r,N-1,1) for r in range(N))))
