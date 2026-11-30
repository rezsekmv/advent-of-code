import os
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "input.txt")).read()
x = y = 0
dx, dy = 0, 1
seen = {(0, 0)}
ans = None
for tok in s.replace(",", " ").split():
    if tok[0] == "R":
        dx, dy = dy, -dx
    else:
        dx, dy = -dy, dx
    for _ in range(int(tok[1:])):
        x += dx; y += dy
        if (x, y) in seen:
            ans = abs(x) + abs(y)
            break
        seen.add((x, y))
    if ans is not None:
        break
print(ans)
