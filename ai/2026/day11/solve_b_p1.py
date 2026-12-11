import re
a=2026
for l in open("input.txt"):
    l=l.strip()
    if not l:continue
    m=re.match(r"acc = (.+?)(?: if acc ([<>]) (-?\d+))?$",l)
    e,op,y=m.groups()
    if op:
        y=int(y)
        if op=='<' and not a<y:continue
        if op=='>' and not a>y:continue
    m2=re.match(r"acc \+ (-?\d+)$",e)
    if m2:a+=int(m2.group(1))
    else:
        a=int(re.match(r"(-?\d+) - acc$",e).group(1))-a
print(a)
