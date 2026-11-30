P=[tuple(map(int,l.split(','))) for l in open('input.txt')]
n=len(P)
E=[(P[i],P[(i+1)%n]) for i in range(n)]
E=[(min(p[0],q[0]),max(p[0],q[0]),min(p[1],q[1]),max(p[1],q[1])) for p,q in E]
pairs=[]
for i in range(n):
    for j in range(i+1,n):
        x1,y1=P[i];x2,y2=P[j]
        lx,hx=sorted((x1,x2));ly,hy=sorted((y1,y2))
        pairs.append(((hx-lx+1)*(hy-ly+1),lx,hx,ly,hy))
pairs.sort(reverse=True)
a1=pairs[0][0]
a2=0
for A,lx,hx,ly,hy in pairs:
    for a,b,c,d in E:
        if b>lx and a<hx and d>ly and c<hy:break
    else:
        a2=A;break
print(a1,a2)
