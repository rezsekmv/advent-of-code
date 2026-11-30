p=50;a=b=0
for l in open('input.txt').read().split():
    n=int(l[1:])
    if l[0]=='R':
        b+=(p+n)//100; p=(p+n)%100
    else:
        b+=((100-p)%100+n)//100; p=(p-n)%100
    a+=p==0
print(a,b)
