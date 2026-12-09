import sys
from collections import deque
sys.setrecursionlimit(100000)
g=[l.rstrip('\n') for l in open('input.txt') if l.strip()]
H=len(g);W=len(g[0])
cells=[(r,c) for r in range(H) for c in range(W) if g[r][c]!='#']
N=len(cells)
cs=set(cells)
nb={x:[] for x in cells}
E0={}
for (r,c) in cells:
    for dr,dc in ((0,1),(1,0)):
        m=(r+dr,c+dc)
        if m in cs:
            k=((r,c),m)
            E0[k]=None
            nb[(r,c)].append((m,k))
            nb[m].append(((r,c),k))
DIR={'U':(-1,0),'D':(1,0),'L':(0,-1),'R':(0,1)}
S={'|':'UD','-':'LR','F':'DR','7':'DL','L':'UR','J':'UL'}
B={'|':2,'-':3,'F':5,'7':7,'L':11,'J':13}
def key(a,b):
    return (a,b) if a<b else (b,a)
class St:
    pass
def setk(s,k,v,q):
    if s.e[k] is not None:
        return s.e[k]==v
    s.e[k]=v
    a,b=k
    q.append(a);q.append(b)
    if v==1:
        s.deg[a]+=1;s.deg[b]+=1
        if s.deg[a]>2 or s.deg[b]>2:return False
        ea=s.other[a];eb=s.other[b]
        if ea==b:
            if s.cnt+1!=N:return False
            s.cnt+=1
        else:
            s.cnt+=1
            s.other[ea]=eb;s.other[eb]=ea
            k2=key(ea,eb)
            if k2 in s.e and s.e[k2] is None and s.cnt<N-1:
                if not setk(s,k2,0,q):return False
    return True
def prop(s,q):
    while q:
        x=q.popleft()
        c=0;un=[]
        for m,k in nb[x]:
            v=s.e[k]
            if v==1:c+=1
            elif v is None:un.append(k)
        if c>2 or c+len(un)<2:return False
        if un:
            if c==2:
                for k in un:
                    if not setk(s,k,0,q):return False
            elif c+len(un)==2:
                for k in un:
                    if not setk(s,k,1,q):return False
    return True
def cp(s):
    t=St()
    t.e=dict(s.e);t.other=dict(s.other);t.deg=dict(s.deg);t.cnt=s.cnt
    return t
def solve(s,q):
    if not prop(s,q):return None
    pick=None
    for k,v in s.e.items():
        if v is None:
            pick=k;break
    if pick is None:
        return s if s.cnt==N else None
    for v in (1,0):
        t=cp(s)
        q2=deque()
        if setk(t,pick,v,q2):
            r=solve(t,q2)
            if r:return r
    return None
s=St()
s.e=dict(E0);s.other={x:x for x in cells};s.deg={x:0 for x in cells};s.cnt=0
q=deque(cells)
ok=True
for (r,c) in cells:
    ch=g[r][c]
    if ch=='.':continue
    for d,(dr,dc) in DIR.items():
        m=(r+dr,c+dc)
        if m in cs:
            k=key((r,c),m)
            if not setk(s,k,1 if d in S[ch] else 0,q):ok=False
r=solve(s,q)
t=0
for (y,x) in cells:
    ds=''
    for d,(dr,dc) in DIR.items():
        m=(y+dr,x+dc)
        if m in cs and r.e[key((y,x),m)]==1:ds+=d
    for ch,v in S.items():
        if set(v)==set(ds):
            t+=B[ch]*(1+y+1000*x)
print(t)
