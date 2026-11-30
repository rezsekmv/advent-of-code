t=open('input.txt').read().strip()
a=b=0
for r in t.split(','):
    l,h=map(int,r.split('-'))
    for n in range(l,h+1):
        s=str(n);m=len(s)
        if m%2==0 and s[:m//2]==s[m//2:]:a+=n
        if any(m%k==0 and s[:k]*(m//k)==s for k in range(1,m)):b+=n
print(a,b)
