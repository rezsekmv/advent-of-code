a,b=open('input.txt').read().strip().split('\n\n')
R=[tuple(map(int,l.split('-'))) for l in a.split()]
print(sum(any(x<=int(v)<=y for x,y in R) for v in b.split()))
R.sort();t=0;ce=-1
for x,y in R:
    if x>ce: t+=y-x+1; ce=y
    elif y>ce: t+=y-ce; ce=y
print(t)
