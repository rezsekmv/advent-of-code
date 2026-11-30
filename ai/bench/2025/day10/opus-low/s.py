import re,itertools,sys
from fractions import Fraction as F
p1=p2=0
for line in open('input.txt'):
    lt=re.search(r'\[(.*)\]',line).group(1)
    bs=[list(map(int,b.split(','))) for b in re.findall(r'\(([\d,]*)\)',line)]
    tg=list(map(int,re.search(r'\{(.*)\}',line).group(1).split(',')))
    n=len(lt);m=len(bs)
    goal=sum(1<<i for i,c in enumerate(lt) if c=='#')
    masks=[sum(1<<i for i in b) for b in bs]
    best=None
    for k in range(m+1):
        for c in itertools.combinations(masks,k):
            x=0
            for v in c:x^=v
            if x==goal:best=k;break
        if best is not None:break
    p1+=best
    if len(sys.argv)>1:continue
    A=[[F(1 if i in bs[j] else 0) for j in range(m)]+[F(tg[i])] for i in range(n)]
    piv=[];r=0
    for c in range(m):
        pr=next((i for i in range(r,n) if A[i][c]!=0),None)
        if pr is None:continue
        A[r],A[pr]=A[pr],A[r]
        pv=A[r][c];A[r]=[x/pv for x in A[r]]
        for i in range(n):
            if i!=r and A[i][c]!=0:
                f=A[i][c];A[i]=[a-f*b for a,b in zip(A[i],A[r])]
        piv.append(c);r+=1
    free=[c for c in range(m) if c not in piv]
    ub=[min(tg[i] for i in bs[j]) for j in range(m)]
    from math import lcm
    rows=[]
    for i in range(r):
        D=lcm(*[x.denominator for x in A[i]])
        rows.append((ub[piv[i]],D,[int(A[i][f]*D) for f in free],int(A[i][m]*D)))
    bestv=None
    for vals in itertools.product(*[range(ub[f]+1) for f in free]):
        tot=sum(vals);ok=True
        for u,D,co,rhs in rows:
            v=rhs
            for a,b in zip(co,vals):v-=a*b
            if v<0 or v%D or v>u*D:ok=False;break
            tot+=v//D
        if ok and (bestv is None or tot<bestv):bestv=tot
    p2+=int(bestv)
print(p1,p2)
