x = y = 0
dx, dy = 0, 1
for tok in open('input.txt').read().replace(',', ' ').split():
    if tok[0] == 'R':
        dx, dy = dy, -dx
    else:
        dx, dy = -dy, dx
    n = int(tok[1:])
    x += dx * n
    y += dy * n
print(abs(x) + abs(y))
