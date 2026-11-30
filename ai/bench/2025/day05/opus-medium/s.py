a,b=open('input.txt').read().strip().split('\n\n')
R=sorted(tuple(map(int,l.split('-'))) for l in a.split())
print(sum(any(x<=int(i)<=y for x,y in R) for i in b.split()))
t=0;c=-1
for x,y in R:
    x=max(x,c+1)
    if y>=x:t+=y-x+1
    c=max(c,y)
print(t)
