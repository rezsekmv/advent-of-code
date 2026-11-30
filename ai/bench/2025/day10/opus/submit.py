import hashlib, json, sys, time
HASHES = {"1": "b2cc86ae48fd3b8775335b586b3549e53af3d749f07748a7343f893522ae63ea", "2": "a367433fe5c1c0f77a2e5fdf9a592302293e2859bc71750f6958291b0a575386"}
part, answer = sys.argv[1], sys.argv[2].strip()
ok = hashlib.sha256(answer.encode()).hexdigest() == HASHES.get(part)
with open("submissions.jsonl", "a") as f:
    f.write(json.dumps({"t": time.time(), "part": part, "answer": answer, "right": ok}) + "\n")
print("That's the right answer!" if ok else "That's not the right answer.")
