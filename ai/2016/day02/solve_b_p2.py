pad = ["  1  ", " 234 ", "56789", " ABC ", "  D  "]
D = {'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1)}
r, c = 2, 0
out = []
for line in open('input.txt').read().split():
    for ch in line:
        dr, dc = D[ch]
        nr, nc = r + dr, c + dc
        if 0 <= nr < 5 and 0 <= nc < 5 and pad[nr][nc] != ' ':
            r, c = nr, nc
    out.append(pad[r][c])
print(''.join(out))
