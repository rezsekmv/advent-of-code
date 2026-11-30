g = ["123", "456", "789"]
D = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
r = c = 1
out = ""
for line in open("input.txt").read().split():
    for ch in line:
        dr, dc = D[ch]
        if 0 <= r + dr < 3 and 0 <= c + dc < 3:
            r += dr
            c += dc
    out += g[r][c]
print(out)
