import hashlib, json, sys, time
HASHES = {"1": "bcdd41bc222757b7a0940b69ea8696ca559c50102ac5dab0ca85b8b5a1435fdc", "2": "83c44ead73958fe7989a71dbc27eff0ca7ae036dceb24317ea096cc38cab205f"}
part, answer = sys.argv[1], sys.argv[2].strip()
ok = hashlib.sha256(answer.encode()).hexdigest() == HASHES.get(part)
with open("submissions.jsonl", "a") as f:
    f.write(json.dumps({"t": time.time(), "part": part, "answer": answer, "right": ok}) + "\n")
print("That's the right answer!" if ok else "That's not the right answer.")
