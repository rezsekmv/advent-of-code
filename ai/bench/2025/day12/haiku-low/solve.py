import sys, re

def parse(path):
    text = open(path).read()
    blocks = text.strip().split("\n\n")
    shapes = {}
    regions = []
    for b in blocks:
        lines = b.strip().split("\n")
        if re.match(r"^\d+:$", lines[0]):
            idx = int(lines[0][:-1])
            shapes[idx] = lines[1:]
        else:
            for l in lines:
                m = re.match(r"^(\d+)x(\d+): (.*)$", l.strip())
                if m:
                    w, h = int(m.group(1)), int(m.group(2))
                    counts = list(map(int, m.group(3).split()))
                    regions.append((w, h, counts))
    return shapes, regions

shapes, regions = parse(sys.argv[1])
area = [sum(r.count("#") for r in shapes[i]) for i in sorted(shapes)]
fit = impossible = ambiguous = 0
amb_list = []
for w, h, counts in regions:
    total = sum(a * area[i] for i, a in enumerate(counts))
    n = sum(counts)
    if total > w * h:
        impossible += 1
    elif (w // 3) * (h // 3) >= n:
        fit += 1
    else:
        ambiguous += 1
        amb_list.append((w, h, counts, total, w * h))
print("shapes", len(shapes), "regions", len(regions))
print("fit", fit, "impossible", impossible, "ambiguous", ambiguous)
for a in amb_list[:20]:
    print(a)
print("ANSWER_CANDIDATE", fit)
