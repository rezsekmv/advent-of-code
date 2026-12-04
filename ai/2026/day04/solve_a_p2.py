s="".join(open("input.txt").read().split())
n=len(s)
for p in range(1,n+1):
    ok=True
    for r in range(p):
        seen=None
        for c in s[r::p]:
            if c!='?':
                if seen is None:
                    seen=c
                elif seen!=c:
                    ok=False
                    break
        if not ok:
            break
    if ok:
        print(p)
        break
