def best(s,k):
    r="";i=0
    for j in range(k):
        e=len(s)-(k-j-1)
        d=max(s[i:e]);i=s.index(d,i)+1;r+=d
    return int(r)
L=open('input.txt').read().split()
print(sum(best(s,2) for s in L),sum(best(s,12) for s in L))
