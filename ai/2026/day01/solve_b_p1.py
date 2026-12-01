from collections import Counter
c = Counter(l.strip() for l in open("input.txt") if l.strip())
top = c.most_common(4)
print(top)
r = 1
for k, _ in top[:3]:
    r *= int(k)
print(r)
