import sys
P=[tuple(map(int,l.split(','))) for l in open('input.txt') if l.strip()]
n=len(P)
E=[(min(a[0],b[0]),max(a[0],b[0]),min(a[1],b[1]),max(a[1],b[1])) for a,b in zip(P,P[1:]+P[:1])]
def inside(x,y):
    c=False
    for (ax,ay),(bx,by) in zip(P,P[1:]+P[:1]):
        if ax==bx and (ay>y)!=(by>y) and ax>x: c=not c
    return c
p1=p2=0
C=[]
for i in range(n):
    for j in range(i+1,n):
        a,b=P[i],P[j]
        ar=(abs(a[0]-b[0])+1)*(abs(a[1]-b[1])+1)
        p1=max(p1,ar); C.append((ar,i,j))
C.sort(reverse=True)
for ar,i,j in C:
    a,b=P[i],P[j]
    x1,x2=sorted((a[0],b[0]));y1,y2=sorted((a[1],b[1]))
    if any(ex2>x1 and ex1<x2 and ey2>y1 and ey1<y2 for ex1,ex2,ey1,ey2 in E): continue
    if x1<x2 and y1<y2 and not inside((x1+x2)/2,(y1+y2)/2): continue
    p2=ar;break
print(p1,p2)
