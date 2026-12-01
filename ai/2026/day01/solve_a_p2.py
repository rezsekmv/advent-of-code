import sys
from collections import Counter
c=Counter(open('input.txt').read().split())
s=sorted(c.items(),key=lambda x:x[1])[:4]
print(s,file=sys.stderr)
a,b,d=(int(k) for k,_ in s[:3])
print(a*b*d)
