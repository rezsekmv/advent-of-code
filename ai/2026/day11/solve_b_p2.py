import re
P=[]
for l in open("input.txt"):
    l=l.strip()
    if not l:continue
    e,op,y=re.match(r"acc = (.+?)(?: if acc ([<>]) (-?\d+))?$",l).groups()
    m2=re.match(r"acc \+ (-?\d+)$",e)
    if m2:t=(1,int(m2.group(1)))
    else:t=(-1,int(re.match(r"(-?\d+) - acc$",e).group(1)))
    P.append((t,op,int(y) if y else None))
INF=10**30
segs=[(-INF,INF,1,0)]
for (s,c),op,y in P:
    ns=[]
    for lo,hi,a,b in segs:
        if a==1:vlo,vhi=lo+b,hi+b
        else:vlo,vhi=b-hi,b-lo
        def tr(L,H):
            if L>H:return
            if a==1:ns.append((L-b,H-b,s*a,s*b+c))
            else:ns.append((b-H,b-L,s*a,s*b+c))
        def keep(L,H):
            if L>H:return
            if a==1:ns.append((L-b,H-b,a,b))
            else:ns.append((b-H,b-L,a,b))
        if op is None:tr(vlo,vhi)
        elif op=='<':
            tr(vlo,min(vhi,y-1));keep(max(vlo,y),vhi)
        else:
            tr(max(vlo,y+1),vhi);keep(vlo,min(vhi,y))
    segs=ns
cnt=0
for lo,hi,a,b in segs:
    x=(2026-b)*a
    if lo<=x<=hi:cnt+=1
print(cnt)
