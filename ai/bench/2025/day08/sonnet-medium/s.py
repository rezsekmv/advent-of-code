from collections import Counter
p=[tuple(map(int,l.split(','))) for l in open('input.txt').read().split()]
n=len(p)
e=sorted((sum((a-b)**2 for a,b in zip(p[i],p[j])),i,j) for i in range(n) for j in range(i))
f=list(range(n))
def g(x):
    while f[x]!=x:
        f[x]=f[f[x]];x=f[x]
    return x
c=n
for k,(d,i,j) in enumerate(e):
    if k==1000:
        s=sorted(Counter(g(x) for x in range(n)).values())[-3:]
        print(1,s[0]*s[1]*s[2])
    a,b=g(i),g(j)
    if a!=b:
        f[a]=b;c-=1
        if c==1:
            print(2,p[i][0]*p[j][0]);break
