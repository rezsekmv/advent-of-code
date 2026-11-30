s = open('input.txt').read().replace(',', ' ').split()
x = y = 0
dx, dy = 0, 1
for t in s:
    dx, dy = (-dy, dx) if t[0] == 'L' else (dy, -dx)
    n = int(t[1:])
    x += dx * n
    y += dy * n
print(abs(x) + abs(y))
