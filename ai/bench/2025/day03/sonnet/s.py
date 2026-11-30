L=open('input.txt').read().split()
def f(s,k):
    r=''
    for i in range(k):
        e=len(s)-(k-i-1)
        c=max(s[:e]);j=s.index(c);r+=c;s=s[j+1:]
    return int(r)
print(sum(f(s,2) for s in L),sum(f(s,12) for s in L))
