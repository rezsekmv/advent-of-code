import sys
from collections import Counter
c = Counter(open("input.txt").read().split())
t = c.most_common(5)
print(t, file=sys.stderr)
a, b, d = [int(k) for k, _ in t[:3]]
print(a * b * d)
