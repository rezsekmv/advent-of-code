def best(s,k):
    r=[];i=0
    for left in range(k,0,-1):
        j=max(range(i,len(s)-left+1),key=lambda x:(s[x],-x));r.append(s[j]);i=j+1
    return int(''.join(r))
L=open('input.txt').read().split()
print(sum(best(l,2) for l in L),sum(best(l,12) for l in L))
