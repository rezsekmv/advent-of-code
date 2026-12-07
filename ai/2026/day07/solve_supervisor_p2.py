import sys
from fractions import Fraction as F
lines=open(sys.argv[1]).read().splitlines()
def solve(axis):
    eqs=[]  # (dict var->coef, const) meaning sum coef*var = const
    for l in lines:
        t=l.split();n=t[0]
        if t[2]=='at': eqs.append(({n:F(1)},F(int(t[3].split(',')[axis]))))
        elif t[2]=='between':
            a,b=t[3],t[5]; d={n:F(2)}; d[a]=d.get(a,0)-1; d[b]=d.get(b,0)-1; eqs.append((d,F(0)))
        else:
            dv=int(t[2].split(',')[axis]);s=t[4]
            d={n:F(1)}; d[s]=d.get(s,0)-1; eqs.append((d,F(dv)))
    piv={}  # var -> (dict,const) row with var as pivot coef 1
    for d,c in eqs:
        d=dict(d)
        # reduce by existing pivots
        changed=True
        while True:
            ks=[k for k in d if k in piv and d[k]!=0]
            if not ks: break
            for k in ks:
                co=d.pop(k)
                if co==0: continue
                pd,pc=piv[k]
                for v,w in pd.items():
                    if v==k: continue
                    d[v]=d.get(v,0)-co*w
                c-=co*pc
        d={k:v for k,v in d.items() if v!=0}
        if not d:
            if c!=0: print('inconsistent',axis)
            continue
        k=next(iter(d)); co=d[k]
        nd={v:w/co for v,w in d.items()}; nc=c/co
        # back-substitute into existing pivots
        for pk,(pd,pc) in list(piv.items()):
            if k in pd:
                w=pd.pop(k)
                for v,ww in nd.items():
                    if v==k: continue
                    pd[v]=pd.get(v,0)-w*ww
                pd2={v:x for v,x in pd.items() if x!=0}
                piv[pk]=(pd2,pc-w*nc)
        piv[k]=(nd,nc)
    return piv
for ax in (0,1):
    piv=solve(ax)
    r=piv.get(sys.argv[2])
    print(ax, r if r is None else ({k:v for k,v in r[0].items() if k!='X'}, r[1]))
    det=[k for k,(d,c) in piv.items() if len(d)==1]
    print(' determined',len(det))
