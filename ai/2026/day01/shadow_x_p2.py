import sys
from collections import Counter
c = Counter(open('/Users/tony/marveen/projects/advent-of-code/ai/2026/day01/input.txt').read().split())
t = sorted(c.items(), key=lambda kv: kv[1])[:5]
print(t, file=sys.stderr)
a = 1
for k, _ in t[:3]:
    a *= int(k)
print(a)
