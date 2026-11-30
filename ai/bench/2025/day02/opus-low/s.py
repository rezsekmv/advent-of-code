rs=[tuple(map(int,p.split('-'))) for p in open('input.txt').read().strip().split(',')]
mx=max(b for a,b in rs)
L=len(str(mx))
s1=set();s2=set()
for k in range(1,L//2+1):
    for base in range(10**(k-1),10**k):
        b=str(base)
        for r in range(2,L//k+1):
            n=int(b*r)
            if n>mx: break
            if any(a<=n<=c for a,c in rs):
                s2.add(n)
                if r==2: s1.add(n)
print(sum(s1),sum(s2))
