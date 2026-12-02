s = open("input.txt").read().strip()
order = "roygbv"
pos = 0
total = 0
for c in s:
    if c not in order:
        continue
    t = order.index(c)
    d = (t - pos) % 6
    if d == 0:
        d = 6
    total += d
    pos = t
print(total)
