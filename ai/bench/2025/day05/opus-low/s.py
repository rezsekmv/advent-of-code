a,b=open('input.txt').read().strip().split('\n\n')
R=[tuple(map(int,l.split('-'))) for l in a.split()]
ids=list(map(int,b.split()))
print(sum(any(x<=i<=y for x,y in R) for i in ids))
R.sort();t=0;cs=ce=None
for x,y in R:
    if ce is None or x>ce+1:
        if ce is not None:t+=ce-cs+1
        cs,ce=x,y
    else: ce=max(ce,y)
t+=ce-cs+1;print(t)
