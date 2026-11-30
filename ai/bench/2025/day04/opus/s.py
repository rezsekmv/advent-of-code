g=set()
for r,l in enumerate(open('input.txt').read().split()):
    for c,ch in enumerate(l):
        if ch=='@':g.add((r,c))
D=[(a,b) for a in(-1,0,1) for b in(-1,0,1) if a or b]
n=lambda p:sum((p[0]+a,p[1]+b) in g for a,b in D)
print(sum(n(p)<4 for p in g))
t=0
while True:
    rm=[p for p in g if n(p)<4]
    if not rm:break
    t+=len(rm);g-=set(rm)
print(t)
