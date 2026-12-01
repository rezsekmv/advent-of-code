rows = [list(map(int, l.split())) for l in open("input.txt") if l.strip()]
count = 0
for i in range(0, len(rows) - 2, 3):
    for c in range(3):
        t = sorted(rows[i + k][c] for k in range(3))
        if t[0] + t[1] > t[2]:
            count += 1
print(count)
