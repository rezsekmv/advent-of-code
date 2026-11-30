import sys

def solve(path):
    pos = 50
    part1 = 0
    part2 = 0
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            d = int(line[1:])
            if line[0] == 'R':
                part2 += (pos + d) // 100 - pos // 100
                pos = (pos + d) % 100
            else:
                s = (100 - pos) % 100
                part2 += (s + d) // 100 - s // 100
                pos = (pos - d) % 100
            if pos == 0:
                part1 += 1
    return part1, part2

if __name__ == "__main__":
    p1, p2 = solve(sys.argv[1] if len(sys.argv) > 1 else "input.txt")
    print("part1:", p1)
    print("part2:", p2)
