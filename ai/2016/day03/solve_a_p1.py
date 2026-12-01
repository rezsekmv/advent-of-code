count = 0
with open("input.txt") as f:
    for line in f:
        parts = line.split()
        if len(parts) != 3:
            continue
        a, b, c = sorted(map(int, parts))
        if a + b > c:
            count += 1
print(count)
