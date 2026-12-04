import sys
tot=0
for line in open("input.txt").read().split():
    n=len(line)
    for p in range(1,n+1):
        ok=True
        for r in range(p):
            s={c for c in line[r::p] if c!='?'}
            if len(s)>1:
                ok=False
                break
        if ok:
            tot+=p
            break
print(tot)
