import bisect
rs=[tuple(map(int,x.split('-'))) for x in open('input.txt').read().strip().split(',')]
mx=max(b for a,b in rs); L=len(str(mx))
s1=set();s2=set()
for k in range(1,L//2+1):
    for base in range(10**(k-1),10**k):
        s=str(base)
        r=2
        while k*r<=L:
            n=int(s*r)
            if r==2:s1.add(n)
            s2.add(n); r+=1
def tot(S): return sum(n for n in S if any(a<=n<=b for a,b in rs))
print(tot(s1),tot(s2))
