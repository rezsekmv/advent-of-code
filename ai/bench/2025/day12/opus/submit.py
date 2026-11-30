import hashlib, json, sys, time
HASHES = {"1": "d11501b090fb2749f2c49284394dd36fe0ac76eb1a52cb3bba260dbc119ec46e"}
part, answer = sys.argv[1], sys.argv[2].strip()
ok = hashlib.sha256(answer.encode()).hexdigest() == HASHES.get(part)
with open("submissions.jsonl", "a") as f:
    f.write(json.dumps({"t": time.time(), "part": part, "answer": answer, "right": ok}) + "\n")
print("That's the right answer!" if ok else "That's not the right answer.")
