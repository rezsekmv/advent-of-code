import re
blocks=open('input.txt').read().strip().split('\n\n')
sizes=[b.count('#') for b in blocks[:-1]]
a=b2=0
for l in blocks[-1].splitlines():
    n=list(map(int,re.findall(r'\d+',l)));w,h=n[:2];c=n[2:]
    if sum(x*y for x,y in zip(c,sizes))<=w*h: a+=1
    if (w//3)*(h//3)>=sum(c): b2+=1
print(a,b2)
