import re,sys
from fractions import Fraction as F
def parse(l):
    t=re.search(r'\[(.*?)\]',l).group(1)
    bs=[tuple(map(int,x.split(','))) for x in re.findall(r'\(([\d,]+)\)',l)]
    j=list(map(int,re.search(r'\{(.*?)\}',l).group(1).split(',')))
    return t,bs,j
L=[parse(l) for l in open('input.txt') if l.strip()]
def p1():
    tot=0
    for t,bs,_ in L:
        tg=sum(1<<i for i,c in enumerate(t) if c=='#')
        ms=[sum(1<<i for i in b) for b in bs]
        best=99
        for s in range(1<<len(ms)):
            x=0;c=0
            for i,m in enumerate(ms):
                if s>>i&1:x^=m;c+=1
            if x==tg and c<best:best=c
        tot+=best
    return tot
def solve(bs,j):
    n=len(j);m=len(bs)
    A=[[F(1 if i in b else 0) for b in bs]+[F(j[i])] for i in range(n)]
    piv=[];r=0
    for c in range(m):
        k=next((i for i in range(r,n) if A[i][c]!=0),None)
        if k is None:continue
        A[r],A[k]=A[k],A[r]
        pv=A[r][c];A[r]=[v/pv for v in A[r]]
        for i in range(n):
            if i!=r and A[i][c]!=0:
                f=A[i][c];A[i]=[a-f*b for a,b in zip(A[i],A[r])]
        piv.append(c);r+=1
    free=[c for c in range(m) if c not in piv]
    ub=[min(j[i] for i in bs[c]) for c in range(m)]
    best=[10**9]
    rows=[(piv[i],A[i]) for i in range(r)]
    def rec(k,vals,s):
        if s>=best[0]:return
        if k==len(free):
            tot=s
            for pc,row in rows:
                v=row[m]-sum(row[f]*vals[f] for f in free)
                if v<0 or v.denominator!=1:return
                tot+=int(v)
            if tot<best[0]:best[0]=tot
            return
        f=free[k]
        for v in range(ub[f]+1):
            vals[f]=v;rec(k+1,vals,s+v)
        vals[f]=0
    rec(0,{},0)
    return best[0],len(free)
def p2():
    tot=0
    for t,bs,j in L:
        b,_=solve(bs,j);tot+=b
    return tot
if sys.argv[1]=='1': print(p1())
elif sys.argv[1]=='f': print(max(solve(bs,j)[1] for t,bs,j in L))
else: print(p2())
