import hashlib, json, sys, time
HASHES = {"1": "a367613375c7fcd7402955ec5143e208948604a13765c1805450f350ba570d3d", "2": "b4170c25efd27ef305728ccb5276772a9ad321e43fa9fa03cb78e3a662a9aa43"}
part, answer = sys.argv[1], sys.argv[2].strip()
ok = hashlib.sha256(answer.encode()).hexdigest() == HASHES.get(part)
with open("submissions.jsonl", "a") as f:
    f.write(json.dumps({"t": time.time(), "part": part, "answer": answer, "right": ok}) + "\n")
print("That's the right answer!" if ok else "That's not the right answer.")
