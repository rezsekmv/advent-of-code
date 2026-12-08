import re
from math import isqrt
t=open("input.txt").read()
seed=re.search(r"Seed:\s*(\S+)",t).group(1)
st=int(re.search(r"start:\s*(\d+)",t).group(1))+100000000000000
ln=int(re.search(r"length:\s*(\d+)",t).group(1))
L0=len(seed)
def get(p):
    while p>=L0:
        q=p-L0
        n=max(1,(isqrt(8*q+1)-1)//2)
        while n*(n-1)//2>q:n-=1
        while n*(n+1)//2<=q:n+=1
        j=q-n*(n-1)//2
        p=2*n-2-j
    return seed[p]
print("".join(get(st-1+i) for i in range(ln)))
