from collections import Counter
P=[tuple(map(int,l.split(','))) for l in open('input.txt').read().split()]
n=len(P)
E=sorted(((a[0]-b[0])**2+(a[1]-b[1])**2+(a[2]-b[2])**2,i,j) for i,a in enumerate(P) for j in range(i+1,n) for b in [P[j]])
par=list(range(n))
def f(x):
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
c=n
for k,(d,i,j) in enumerate(E):
    if k==1000:
        s=sorted(Counter(f(x) for x in range(n)).values())[-3:]
        print(s[0]*s[1]*s[2])
    a,b=f(i),f(j)
    if a!=b:
        par[a]=b;c-=1
        if c==1: print(P[i][0]*P[j][0]);break
