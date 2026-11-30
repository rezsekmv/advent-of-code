from collections import Counter
P=[tuple(map(int,l.split(','))) for l in open('input.txt')]
n=len(P)
E=sorted((sum((a-b)**2 for a,b in zip(P[i],P[j])),i,j) for i in range(n) for j in range(i))
p=list(range(n))
def f(x):
    while p[x]!=x:
        p[x]=p[p[x]];x=p[x]
    return x
c=n
for k,(d,i,j) in enumerate(E):
    if k==1000:
        s=sorted(Counter(f(x) for x in range(n)).values())[-3:]
        print(1,s[0]*s[1]*s[2])
    a,b=f(i),f(j)
    if a!=b:
        p[a]=b;c-=1
        if c==1:
            print(2,P[i][0]*P[j][0]);break
