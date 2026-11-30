import hashlib, json, sys, time
HASHES = {"1": "c22e1a4acbd2d996ff19a852585f9434883c30124f6b118eb9152fe4e5ee7994", "2": "e34fa59b23498977b0dfc2b6a115843e0f278f59e7daf5f4352f7432c2355e6a"}
part, answer = sys.argv[1], sys.argv[2].strip()
ok = hashlib.sha256(answer.encode()).hexdigest() == HASHES.get(part)
with open("submissions.jsonl", "a") as f:
    f.write(json.dumps({"t": time.time(), "part": part, "answer": answer, "right": ok}) + "\n")
print("That's the right answer!" if ok else "That's not the right answer.")
