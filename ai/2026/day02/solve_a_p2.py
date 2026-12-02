from collections import Counter

s = open("input.txt").read().strip()
order = "roygbv"
cnt = Counter(c for c in s if c in order)
pos = 0
total = 0
n = sum(cnt.values())
for _ in range(n):
    best = -1
    bt = None
    for t in range(6):
        if cnt[order[t]] > 0:
            d = (t - pos) % 6
            if d == 0:
                d = 6
            if d > best:
                best = d
                bt = t
    cnt[order[bt]] -= 1
    total += best
    pos = bt
print(total)
