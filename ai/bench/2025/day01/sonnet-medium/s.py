p=50;a=b=0
for l in open('input.txt'):
    l=l.strip()
    if not l:continue
    d=1 if l[0]=='R' else -1;n=int(l[1:])
    for _ in range(n):
        p=(p+d)%100
        if p==0:b+=1
    if p==0:a+=1
print(a,b)
