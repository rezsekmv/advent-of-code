import sys


def ranges(text):
    for part in text.strip().split(','):
        part = part.strip()
        if part:
            a, b = part.split('-')
            yield int(a), int(b)


def invalid_ids(lo, hi, exact_reps=None):
    """Invalid IDs in [lo, hi]: a k-digit block (no leading zero) repeated r times.
    exact_reps=2 -> part 1 (exactly twice); None -> part 2 (at least twice)."""
    found = set()
    maxlen = len(str(hi))
    for k in range(1, maxlen // 2 + 1):
        r_values = [exact_reps] if exact_reps else range(2, maxlen // k + 1)
        for r in r_values:
            total = k * r
            if total > maxlen:
                continue
            M = sum(10 ** (k * i) for i in range(r))  # block repeated r times = s * M
            s_lo = max(10 ** (k - 1), -(-lo // M))
            s_hi = min(10 ** k - 1, hi // M)
            for s in range(s_lo, s_hi + 1):
                found.add(s * M)
    return found


def solve(text, part):
    total = 0
    for lo, hi in ranges(text):
        total += sum(invalid_ids(lo, hi, 2 if part == 1 else None))
    return total


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'example':
        text = ("11-22,95-115,998-1012,1188511880-1188511890,222220-222224,"
                "1698522-1698528,446443-446449,38593856-38593862,565653-565659,"
                "824824821-824824827,2121212118-2121212124")
    else:
        with open('input.txt') as f:
            text = f.read()
    print('part1', solve(text, 1))
    print('part2', solve(text, 2))
