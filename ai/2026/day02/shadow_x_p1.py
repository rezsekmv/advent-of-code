s = open('/Users/tony/marveen/projects/advent-of-code/ai/2026/day02/input.txt').read().strip()
p = 0
t = 0
for c in s:
    i = "roygbv".find(c)
    if i < 0:
        continue
    t += (i - p) % 6 or 6
    p = i
print(t)
