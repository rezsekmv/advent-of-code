R=[tuple(map(int,x.split('-'))) for x in open('input.txt').read().strip().split(',')]
mx=max(b for a,b in R)
p1=set();p2=set()
for L in range(1,len(str(mx))//2+1):
    for s in range(10**(L-1),10**L):
        t=str(s);k=2
        while len(t)*k<=len(str(mx)):
            v=int(t*k)
            if any(a<=v<=b for a,b in R):
                p2.add(v)
                if k==2:p1.add(v)
            k+=1
print(sum(p1),sum(p2))
