from collections import Counter
P=[tuple(map(int,l.split(','))) for l in open('input.txt').read().split()]
n=len(P)
E=sorted((sum((a-b)**2 for a,b in zip(P[i],P[j])),i,j) for i in range(n) for j in range(i+1,n))
par=list(range(n))
def f(x):
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
comp=n
for k,(d,i,j) in enumerate(E):
    if k==1000:
        s=sorted(Counter(f(x) for x in range(n)).values())[::-1]
        print(s[0]*s[1]*s[2])
    a,b=f(i),f(j)
    if a!=b:
        par[a]=b; comp-=1
        if comp==1: print(P[i][0]*P[j][0]); break
