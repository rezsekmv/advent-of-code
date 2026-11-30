R=[tuple(map(int,x.split('-'))) for x in open('input.txt').read().strip().split(',')]
def gen(part2):
    s=set()
    for L in range(2,11):
        for k in range(1,L//2+1):
            if L%k: continue
            if not part2 and L!=2*k: continue
            for b in range(10**(k-1),10**k):
                s.add(int(str(b)*(L//k)))
    return s
for p in (0,1):
    c=gen(p);print(sum(v for v in c if any(a<=v<=b for a,b in R)))
