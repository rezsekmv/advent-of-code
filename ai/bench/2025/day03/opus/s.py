def best(s,k):
    r=[];i=0
    for left in range(k,0,-1):
        seg=s[i:len(s)-left+1];m=max(seg);i+=seg.index(m)+1;r.append(m)
    return int(''.join(r))
L=open('input.txt').read().split()
print(sum(best(x,2) for x in L),sum(best(x,12) for x in L))
