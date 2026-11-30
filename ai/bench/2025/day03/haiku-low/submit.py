import hashlib, json, sys, time
HASHES = {"1": "086cb3b70fd2b76f4b0df62f90c06f51eac4c85b0dc14a77771773dbf1acabe5", "2": "8e4061643b52c8ccf7ab8b4ab87382b5db272e35c5982db599dd0bb4f8958ca7"}
part, answer = sys.argv[1], sys.argv[2].strip()
ok = hashlib.sha256(answer.encode()).hexdigest() == HASHES.get(part)
with open("submissions.jsonl", "a") as f:
    f.write(json.dumps({"t": time.time(), "part": part, "answer": answer, "right": ok}) + "\n")
print("That's the right answer!" if ok else "That's not the right answer.")
