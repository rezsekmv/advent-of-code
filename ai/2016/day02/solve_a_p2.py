g = ["  1  ", " 234 ", "56789", " ABC ", "  D  "]
r, c = 2, 0
out = ""
d = {'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1)}
for l in open('input.txt').read().split():
    for ch in l:
        a, b = r + d[ch][0], c + d[ch][1]
        if 0 <= a < 5 and 0 <= b < 5 and g[a][b] != ' ':
            r, c = a, b
    out += g[r][c]
print(out)
