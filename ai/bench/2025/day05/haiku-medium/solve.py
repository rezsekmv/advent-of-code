import bisect
import sys


def merge(ranges):
    ranges.sort()
    out = []
    for lo, hi in ranges:
        if out and lo <= out[-1][1] + 1:
            out[-1][1] = max(out[-1][1], hi)
        else:
            out.append([lo, hi])
    return out


def main():
    text = open(sys.argv[1]).read()
    top, _, bottom = text.partition("\n\n")
    ranges = []
    for line in top.strip().splitlines():
        a, b = line.strip().split("-")
        ranges.append((int(a), int(b)))
    merged = merge(ranges)
    ids = [int(x) for x in bottom.split()]
    starts = [m[0] for m in merged]
    part1 = 0
    for i in ids:
        j = bisect.bisect_right(starts, i) - 1
        if j >= 0 and merged[j][0] <= i <= merged[j][1]:
            part1 += 1
    part2 = sum(hi - lo + 1 for lo, hi in merged)
    print("part1", part1)
    print("part2", part2)


main()
