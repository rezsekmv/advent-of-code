import re
t=open('input.txt').read().split('\n\n')
sh=[b.count('#') for b in t[:-1]]
a=b=c=0
for l in t[-1].split('\n'):
    if not l.strip():continue
    w,h,*n=map(int,re.findall(r'\d+',l))
    if (w//3)*(h//3)>=sum(n): a+=1
    elif sum(x*y for x,y in zip(n,sh))>w*h: b+=1
    else: c+=1
print(a,b,c)
