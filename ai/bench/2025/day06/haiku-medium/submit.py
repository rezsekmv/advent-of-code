import hashlib, json, sys, time
HASHES = {"1": "be48ca36cf0a2ab16877484bd4629b5e00f56d13b70e82240e06dbeafefea9db", "2": "ebb3e70cb0568089fda95b0679fa58c6c639daeb4bc89dd370ad761d5276da20"}
part, answer = sys.argv[1], sys.argv[2].strip()
ok = hashlib.sha256(answer.encode()).hexdigest() == HASHES.get(part)
with open("submissions.jsonl", "a") as f:
    f.write(json.dumps({"t": time.time(), "part": part, "answer": answer, "right": ok}) + "\n")
print("That's the right answer!" if ok else "That's not the right answer.")
