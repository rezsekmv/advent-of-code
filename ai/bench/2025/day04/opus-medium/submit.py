import hashlib, json, sys, time
HASHES = {"1": "ed6f2060379b3b2192ea06e51b6e771f0ef931e9efc702f767da99869d4e67f7", "2": "5d2f20530ac39a03ae7c469c554f185030e676c02748ff5f6bcae2999e37e2d0"}
part, answer = sys.argv[1], sys.argv[2].strip()
ok = hashlib.sha256(answer.encode()).hexdigest() == HASHES.get(part)
with open("submissions.jsonl", "a") as f:
    f.write(json.dumps({"t": time.time(), "part": part, "answer": answer, "right": ok}) + "\n")
print("That's the right answer!" if ok else "That's not the right answer.")
