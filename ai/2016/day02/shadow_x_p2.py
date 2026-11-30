g = ["  1  ", " 234 ", "56789", " ABC ", "  D  "]
x, y = 0, 2
d = {"U": (0, -1), "D": (0, 1), "L": (-1, 0), "R": (1, 0)}
out = ""
for line in open("/Users/tony/marveen/projects/advent-of-code/ai/2016/day02/input.txt").read().split():
    for c in line:
        nx, ny = x + d[c][0], y + d[c][1]
        if 0 <= nx < 5 and 0 <= ny < 5 and g[ny][nx] != " ":
            x, y = nx, ny
    out += g[y][x]
print(out)
