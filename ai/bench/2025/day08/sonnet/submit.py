import hashlib, json, sys, time
HASHES = {"1": "5775c4fe6e3b8b197b97624a74e2324e28bdbcf788f02961eb06303e1e624d17", "2": "05f06abe7e7ee84ff86bbf23c597d136d89c35d0e330fc014a9f32b07dc1f2c9"}
part, answer = sys.argv[1], sys.argv[2].strip()
ok = hashlib.sha256(answer.encode()).hexdigest() == HASHES.get(part)
with open("submissions.jsonl", "a") as f:
    f.write(json.dumps({"t": time.time(), "part": part, "answer": answer, "right": ok}) + "\n")
print("That's the right answer!" if ok else "That's not the right answer.")
