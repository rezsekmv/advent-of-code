import hashlib, json, sys, time
HASHES = {"1": "d253d7b7ace4e06589dd90003f047380ddfdcfb29007b4e815caf48ff09b498b", "2": "9d8dd40e4a14777c1d32bde61c8b158edbae8a4b3d8d606bbe3b3d7adf820652"}
part, answer = sys.argv[1], sys.argv[2].strip()
ok = hashlib.sha256(answer.encode()).hexdigest() == HASHES.get(part)
with open("submissions.jsonl", "a") as f:
    f.write(json.dumps({"t": time.time(), "part": part, "answer": answer, "right": ok}) + "\n")
print("That's the right answer!" if ok else "That's not the right answer.")
