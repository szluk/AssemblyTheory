from pathlib import Path
import csv
from collections import Counter, defaultdict
from scores import vector

D = Path(__file__).resolve().parents[1] / "data"


def spectrum(s):
    a = []
    for k in range(4, len(s) + 1):
        m = Counter(s[i : i + k] for i in range(len(s) - k + 1))
        v = tuple(sorted(x for x in m.values() if x >= 2))
        if not v:
            break
        a.append(v)
    return tuple(a)


def main(check=True):
    groups = defaultdict(list)
    pre = {}
    for i in csv.DictReader(open(D / "M2b.csv")):
        s = i["sequence"]
        a = int(i["ASI"])
        u = i["source"]
        j = (s[:2], s[-2:], Counter(s[t : t + 3] for t in range(len(s) - 2)))
        assert pre.setdefault(u, j) == j
        z = tuple(int(i[t]) for t in ("LZ76", "LZ77", "LZW", "RePair", "Sequitur"))
        if check:
            w = vector(s)
            assert w == z, (u, i["k"])
        groups[u, spectrum(s), z].append((int(i["k"]), a))
    assert len(pre) == 28 and sum(map(len, groups.values())) == 28000
    with open(D / "collisions.csv", "w", newline="") as f:
        o = csv.writer(f, lineterminator="\n")
        o.writerow(
            [
                "source",
                "spectrum_from_k4",
                "LZ76",
                "LZ77",
                "LZW",
                "RePair",
                "Sequitur",
                "min_ASI",
                "max_ASI",
                "n",
                "k_indices",
            ]
        )
        for (u, p, z), v in groups.items():
            a = [r[1] for r in v]
            if min(a) != max(a):
                o.writerow(
                    [u, p, *z, min(a), max(a), len(v), " ".join(str(r[0]) for r in v)]
                )
    print(
        "All groups, non-singletons, varying ASI:",
        len(groups),
        sum(len(v) > 1 for v in groups.values()),
        sum(len(set(a for k, a in v)) > 1 for v in groups.values()),
    )


if __name__ == "__main__":
    main()
