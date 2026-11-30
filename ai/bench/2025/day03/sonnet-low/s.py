def best(l,k):
    r='';i=0;n=len(l)
    for j in range(k):
        e=n-(k-j-1)
        m=max(l[i:e]);i=l.index(m,i,e)+1;r+=m
    return int(r)
L=open('input.txt').read().split()
print(sum(best(l,2) for l in L),sum(best(l,12) for l in L))
