p=50;a=b=0
for l in open('input.txt').read().split():
    d=-1 if l[0]=='L' else 1
    for _ in range(int(l[1:])):
        p=(p+d)%100
        b+=p==0
    a+=p==0
print(a,b)
