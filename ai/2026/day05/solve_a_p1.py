import re
s=open('input.txt').read()
btns=re.findall(r'\[([^\]]*)\]',s)
def press(v,b):
    if b=='oct':
        return int(oct(v)[2:])
    if b=='bksp':
        return v//10
    if '->' in b:
        a,c=b.split('->')
        return int(str(v).replace(a,c))
    if b[0]=='*':
        return v*int(b[1:])
    if b[0]=='/':
        return v//int(b[1:])
    if v==0:
        return int(b)
    return int(str(v)+b)
cur={0}
seen={0}
for _ in range(3):
    nxt=set()
    for v in cur:
        for b in btns:
            nxt.add(press(v,b))
    seen|=nxt
    cur=nxt
print(sum(seen))
