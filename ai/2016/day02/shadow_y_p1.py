PATH = "/Users/tony/marveen/projects/advent-of-code/ai/2016/day02/input.txt"
MOVES = {"U": (0, -1), "D": (0, 1), "L": (-1, 0), "R": (1, 0)}


def main():
    with open(PATH) as f:
        lines = [l.strip() for l in f if l.strip()]
    x, y = 1, 1
    code = []
    for line in lines:
        for c in line:
            dx, dy = MOVES[c]
            x = min(2, max(0, x + dx))
            y = min(2, max(0, y + dy))
        code.append(str(y * 3 + x + 1))
    print("".join(code))


main()
