"""Check frozen evidence without a TTS runtime."""
from collections import Counter
from pathlib import Path
import csv
import hashlib
import json

for filename in ("inputs.sha256", "protocol.sha256"):
    for line in Path(filename).read_text().splitlines():
        digest, name = line.split()
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == digest, name

scripts = json.loads(Path("freeze.json").read_text())
with open("청취평가.csv", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))
assert len(rows) == 108
assert {(r["번호"], r["시드"]) for r in rows} == {
    (i, seed) for i in scripts for seed in ("42", "123", "2026")
}
for mode, col in [("A", "원문판정"), ("B", "변환판정")]:
    grades = {s[:2]: s[3:6] for s in Path(mode+".txt").read_text().splitlines()}
    for row in rows:
        index = ["42", "123", "2026"].index(row["시드"])
        assert grades[row["번호"]][index] == row[col]
        assert scripts[row["번호"]]["normalized"] == row["변환문"]
    print(mode, Counter(r[col] for r in rows))
print(Counter(r["변화"] for r in rows))
