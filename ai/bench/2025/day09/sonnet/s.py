P=[tuple(map(int,l.split(','))) for l in open('input.txt')]
n=len(P)
c=[]
for i in range(n):
    for j in range(i+1,n):
        a,b=P[i],P[j]
        c.append(((abs(a[0]-b[0])+1)*(abs(a[1]-b[1])+1),a,b))
c.sort(reverse=True)
print(c[0][0])
E=[(min(P[i][0],P[(i+1)%n][0]),min(P[i][1],P[(i+1)%n][1]),max(P[i][0],P[(i+1)%n][0]),max(P[i][1],P[(i+1)%n][1])) for i in range(n)]
for ar,a,b in c:
    x1,x2=sorted((a[0],b[0]));y1,y2=sorted((a[1],b[1]))
    if not any(e[0]<x2 and e[2]>x1 and e[1]<y2 and e[3]>y1 for e in E):
        print(ar);break
