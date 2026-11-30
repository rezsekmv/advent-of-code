def best(s,k):
    r='';i=0
    for n in range(k,0,-1):
        sub=s[i:len(s)-n+1];d=max(sub);i+=sub.index(d)+1;r+=d
    return int(r)
L=open('input.txt').read().split()
print(sum(best(l,2) for l in L),sum(best(l,12) for l in L))
