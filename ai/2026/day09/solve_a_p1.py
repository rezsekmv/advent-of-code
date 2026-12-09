from collections import deque
g=[l.rstrip('\n') for l in open('input.txt') if l.strip()]
H=len(g);W=len(g[0])
S={'|':'UD','-':'LR','F':'DR','7':'DL','L':'UR','J':'UL'}
B={'|':2,'-':3,'F':5,'7':7,'L':11,'J':13}
D={'U':(-1,0,'D'),'D':(1,0,'U'),'L':(0,-1,'R'),'R':(0,1,'L')}
P={}
for r in range(H):
    for c in range(W):
        ch=g[r][c]
        if ch=='#':continue
        P[(r,c)]=set(S) if ch=='.' else {ch}
q=deque(P)
inq=set(P)
while q:
    p=q.popleft();inq.discard(p)
    r,c=p
    new=set()
    for s in P[p]:
        ok=True
        for d,(dr,dc,o) in D.items():
            n=P.get((r+dr,c+dc))
            if d in S[s]:
                if n is None or not any(o in S[t] for t in n):
                    ok=False;break
            else:
                if n is not None and all(o in S[t] for t in n):
                    ok=False;break
        if ok:new.add(s)
    if new!=P[p]:
        P[p]=new
        for d,(dr,dc,o) in D.items():
            m=(r+dr,c+dc)
            if m in P and m not in inq:
                inq.add(m);q.append(m)
t=0
for (r,c),s in P.items():
    if len(s)==1:
        t+=B[next(iter(s))]*(1+r+1000*c)
print(t)
