import re
t=open('input.txt').read().split('\n\n')
sh=[b.count('#') for b in t[:-1]]
a=b=0
for l in t[-1].split('\n'):
    if not l.strip():continue
    w,h,*c=map(int,re.findall(r'\d+',l))
    if sum(x*s for x,s in zip(c,sh))<=w*h:a+=1
    if (w//3)*(h//3)>=sum(c):b+=1
print(a,b)
