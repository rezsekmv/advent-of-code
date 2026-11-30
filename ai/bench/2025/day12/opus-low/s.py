import sys
blocks=open(sys.argv[1]).read().strip().split('\n\n')
areas=[b.count('#') for b in blocks[:-1]]
a=b_=c=0
for line in blocks[-1].splitlines():
    d,cs=line.split(':');w,h=map(int,d.split('x'));cs=list(map(int,cs.split()))
    need=sum(x*y for x,y in zip(cs,areas))
    if (w//3)*(h//3)>=sum(cs): a+=1
    elif need>w*h: b_+=1
    else: c+=1
print(a,b_,c)
