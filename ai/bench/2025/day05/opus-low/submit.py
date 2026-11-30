import hashlib, json, sys, time
HASHES = {"1": "c78961d3d782d8a85d9344eedae027f43ce6b9fd35c8f355861a39e0d0ddecc5", "2": "9a76839b70fdbb3a436bf5df257fdc48b17701d728d9b6944e295164d02582c6"}
part, answer = sys.argv[1], sys.argv[2].strip()
ok = hashlib.sha256(answer.encode()).hexdigest() == HASHES.get(part)
with open("submissions.jsonl", "a") as f:
    f.write(json.dumps({"t": time.time(), "part": part, "answer": answer, "right": ok}) + "\n")
print("That's the right answer!" if ok else "That's not the right answer.")
