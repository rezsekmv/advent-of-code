a,b=open('input.txt').read().strip().split('\n\n')
r=[tuple(map(int,l.split('-'))) for l in a.split('\n')]
ids=[int(x) for x in b.split()]
print(sum(any(l<=i<=h for l,h in r) for i in ids))
r.sort();t=0;c=-1
for l,h in r:
    l=max(l,c+1)
    if h>=l:t+=h-l+1;c=h
print(t)
