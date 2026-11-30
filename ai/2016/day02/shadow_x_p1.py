r = c = 1
out = ""
for line in open("/Users/tony/marveen/projects/advent-of-code/ai/2016/day02/input.txt").read().split():
    for ch in line:
        if ch == "U": r = max(0, r - 1)
        elif ch == "D": r = min(2, r + 1)
        elif ch == "L": c = max(0, c - 1)
        elif ch == "R": c = min(2, c + 1)
    out += str(r * 3 + c + 1)
print(out)
