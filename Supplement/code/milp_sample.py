"""Solve a random sample of the panel with the mixed-integer model: 20 shuffles per source, fixed seed.
Takes about half an hour on one core. The comparison is independent of the solver that produced M2b.csv.
"""

import csv
import random
from pathlib import Path
from milp_check import solve

D = Path(__file__).resolve().parents[1] / "data"

if __name__ == "__main__":
    rows = {}
    with (D / "M2b.csv").open() as f:
        for i in csv.DictReader(f):
            rows.setdefault(i["source"], []).append(i)
    rng = random.Random(20261227)
    with (D / "milp_sample.csv").open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["source", "k", "ASI", "milp_value", "milp_bound"])
        n = 0
        for u in sorted(rows):
            for i in sorted(rng.sample(rows[u], 20), key=lambda i: int(i["k"])):
                value, bound = solve(i["sequence"])
                assert value == bound == int(i["ASI"]), (u, i["k"])
                out.writerow([u, i["k"], i["ASI"], value, bound])
                n += 1
    print(n, "sampled shuffles, all with the ASI stored in M2b.csv")
