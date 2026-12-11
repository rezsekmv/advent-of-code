import re
acc = 2026
for line in open("input.txt"):
    line = line.strip()
    if not line:
        continue
    m = re.match(r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$", line)
    a, s, op, y = m.groups()
    if op:
        y = int(y)
        if op == "<" and not acc < y:
            continue
        if op == ">" and not acc > y:
            continue
    if a is not None:
        acc += int(a)
    else:
        acc = int(s) - acc
print(acc)
