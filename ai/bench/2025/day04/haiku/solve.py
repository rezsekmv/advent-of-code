import sys

def load(path):
    with open(path) as f:
        return [line.rstrip("\n") for line in f if line.strip()]

def neighbors_count(grid, r, c):
    n = 0
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            rr, cc = r + dr, c + dc
            if 0 <= rr < len(grid) and 0 <= cc < len(grid[rr]) and grid[rr][cc] == '@':
                n += 1
    return n

def part1(grid):
    return sum(
        1
        for r, row in enumerate(grid)
        for c, ch in enumerate(row)
        if ch == '@' and neighbors_count(grid, r, c) < 4
    )

def part2(grid):
    g = [list(row) for row in grid]
    removed = 0
    while True:
        cur = [''.join(row) for row in g]
        to_remove = [
            (r, c)
            for r, row in enumerate(cur)
            for c, ch in enumerate(row)
            if ch == '@' and neighbors_count(cur, r, c) < 4
        ]
        if not to_remove:
            break
        for r, c in to_remove:
            g[r][c] = '.'
        removed += len(to_remove)
    return removed

if __name__ == "__main__":
    grid = load(sys.argv[1])
    part = sys.argv[2] if len(sys.argv) > 2 else "1"
    print(part1(grid) if part == "1" else part2(grid))
