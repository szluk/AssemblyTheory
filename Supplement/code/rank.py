"""Reproduce Table 2 and enumerate all binary bracketings of its four rows."""

from collections import Counter
import csv
from pathlib import Path
from check import trees
from scores import vector
from exact import solve

D = Path(__file__).resolve().parents[1] / "data"
u, v = "AABAAABBAABA", "AABAABABABAA"
assert Counter(u) == Counter(v) == {"A": 8, "B": 4}
rows = []
hist = []
with (D / "binary.csv").open() as f:
    db = {r["word"]: r for r in csv.DictReader(f)}
cols = ["LZ76", "LZ77", "LZW", "RePair", "Sequitur"]
for name, w, expected in [
    ("u", u, 6),
    ("v", v, 7),
    ("rev_u", u[::-1], 6),
    ("rev_v", v[::-1], 7),
]:
    counts = Counter(map(len, trees(w)))
    trees.cache_clear()
    assert sum(counts.values()) == 58786
    assert min(counts) == expected == solve(w)[0] == int(db[w]["ASI"])
    scores = vector(w)
    assert scores == tuple(int(db[w][k]) for k in cols)
    rows.append(
        [name, w, *scores, expected, db[w]["dictionary"], db[w]["segmentation"]]
    )
    hist.extend([name, cost, n] for cost, n in sorted(counts.items()))
    print(name, w, scores, expected, sorted(counts.items()))
for i in (0, 2):
    assert all(a > b for a, b in zip(rows[i][2:7], rows[i + 1][2:7]))
    assert rows[i][7] < rows[i + 1][7]
for path, fields, data in [
    (
        "rank_reversal.csv",
        ["label", "word", *cols, "ASI", "dictionary", "segmentation"],
        rows,
    ),
    ("bracketings.csv", ["label", "distinct_internal_words", "tree_count"], hist),
]:
    with (D / path).open("w", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(fields)
        writer.writerows(data)
