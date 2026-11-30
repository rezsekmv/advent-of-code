import hashlib, json, sys, time
HASHES = {"1": "cc29b045fb8ea8f9bf9efa3d225bab6de3670af1c7b158c5c988e8977ffb1402", "2": "50f3d25f231ad4e6354c5247c781d761b92638ad47db181a794cd05a2af01593"}
part, answer = sys.argv[1], sys.argv[2].strip()
ok = hashlib.sha256(answer.encode()).hexdigest() == HASHES.get(part)
with open("submissions.jsonl", "a") as f:
    f.write(json.dumps({"t": time.time(), "part": part, "answer": answer, "right": ok}) + "\n")
print("That's the right answer!" if ok else "That's not the right answer.")
