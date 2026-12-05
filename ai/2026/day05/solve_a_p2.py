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
seen={0}
stack=[0]
while stack:
    v=stack.pop()
    for b in btns:
        w=press(v,b)
        if w>9999:
            continue
        if w not in seen:
            seen.add(w)
            stack.append(w)
print(sum(seen))
