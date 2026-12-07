import re
lines = open('input.txt').read().splitlines()
pos = {}
changed = True
while changed and 'SHOVEL' not in pos:
    changed = False
    for l in lines:
        t = l.split()
        n = t[0]
        if n in pos:
            continue
        if t[2] == 'at':
            x, y = map(int, t[3].split(','))
            pos[n] = (x, y)
            changed = True
        elif t[2] == 'between':
            a, b = t[3], t[5]
            if a in pos and b in pos:
                pos[n] = ((pos[a][0] + pos[b][0]) // 2, (pos[a][1] + pos[b][1]) // 2)
                changed = True
        else:
            dx, dy = map(int, t[2].split(','))
            s = t[4]
            if s in pos:
                pos[n] = (pos[s][0] + dx, pos[s][1] + dy)
                changed = True
print("%d,%d" % pos['SHOVEL'])
