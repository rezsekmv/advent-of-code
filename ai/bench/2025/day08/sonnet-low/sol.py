P=[tuple(map(int,l.split(','))) for l in open('input.txt')]
n=len(P)
E=sorted(((P[i][0]-P[j][0])**2+(P[i][1]-P[j][1])**2+(P[i][2]-P[j][2])**2,i,j) for i in range(n) for j in range(i+1,n))
p=list(range(n));s=[1]*n
def f(x):
    while p[x]!=x:
        p[x]=p[p[x]];x=p[x]
    return x
c=n
for k,(d,i,j) in enumerate(E):
    if k==1000:
        t=sorted((s[x] for x in range(n) if f(x)==x),reverse=True)
        print(1,t[0]*t[1]*t[2])
    a,b=f(i),f(j)
    if a!=b:
        p[a]=b;s[b]+=s[a];c-=1
        if c==1:
            print(2,P[i][0]*P[j][0]);break
