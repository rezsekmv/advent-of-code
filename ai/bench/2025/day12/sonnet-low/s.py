t=open('input.txt').read().split('\n\n')
sh=[b.count('#') for b in t[:-1]]
a=b=0
for l in t[-1].split('\n'):
    if not l:continue
    d,r=l.split(': ');w,h=map(int,d.split('x'));c=list(map(int,r.split()))
    if sum(x*y for x,y in zip(sh,c))<=w*h:a+=1
    if sum(c)<=(w//3)*(h//3):b+=1
print(a,b)
