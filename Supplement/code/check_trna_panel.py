"""Reproduce the group counts in the manuscript. Run with assertions enabled."""

from panel import D, spectrum, vector
from exact import inventory
from collections import Counter, defaultdict
import csv


def rows(name):
    with (D / name).open() as f:
        yield from csv.DictReader(f)


templates = {i["source"]: i["sequence"] for i in rows("templates.csv")}
assert len(templates) == 28 and len(set(templates.values())) == 25
bounds = {}
for row in rows("asi_bounds.csv"):
    key = row["id"], int(row["k"])
    assert (
        row["status"] == "exact" and row["asi"] == row["asi_lower"] == row["asi_upper"]
    )
    assert key not in bounds
    bounds[key] = int(row["asi"])
print("Exact records with matching bounds:", len(bounds), flush=True)
groups = [defaultdict(list) for _ in range(5)]
seen = set()
for i in rows("M2b.csv"):
    s, u, k, a = i["sequence"], i["source"], int(i["k"]), int(i["ASI"])
    assert s not in seen and bounds.pop((u, k)) == a
    seen.add(s)
    f = tuple(int(i[t]) for t in ("LZ76", "LZ77", "LZW", "RePair", "Sequitur"))
    inv = inventory(s)
    key = spectrum(s), f
    for g, j in zip(
        groups,
        [
            (u, key),
            (templates[u], key),
            (u, key, vector(s[::-1])),
            (u, inv),
            (u, inv, f),
        ],
    ):
        g[j].append((u, k, a))
assert not bounds and len(seen) == 28000
with open(D / "panel_checks.csv", "w", newline="") as out:
    w = csv.writer(out, lineterminator="\n")
    w.writerow(
        [
            "comparison",
            "groups",
            "non_singleton",
            "variable_ASI",
            "range1",
            "range2",
            "range3",
        ]
    )
    for name, g in zip(
        ["forward", "pooled_templates", "both_directions", "named", "named_forward"],
        groups,
    ):
        multi = [v for v in g.values() if len(v) > 1]
        h = Counter(max(t[-1] for t in v) - min(t[-1] for t in v) for v in multi)
        row = [name, len(g), len(multi), len(multi) - h[0], h[1], h[2], h[3]]
        print(row)
        w.writerow(row)
        if name == "named_forward":
            print("Shared inventory and forward scores:", multi)
with open(D / "named_groups.csv", "w", newline="") as out:
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["source", "shuffle_ids", "ASI_values"])
    for v in groups[3].values():
        if len(v) > 1:
            w.writerow(
                [
                    v[0][0],
                    " ".join(str(t[1]) for t in v),
                    " ".join(str(t[2]) for t in v),
                ]
            )
