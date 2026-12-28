import csv, itertools
from collections import defaultdict
from pathlib import Path
from scores import vector
from exact import inventory, solve


def main():
    out = Path(__file__).resolve().parents[1] / "data" / "binary.csv"
    with out.open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            [
                "word",
                "ASI",
                "LZ76",
                "LZ77",
                "LZW",
                "RePair",
                "Sequitur",
                "revLZ76",
                "revLZ77",
                "revLZW",
                "revRePair",
                "revSequitur",
                "dictionary",
                "segmentation",
            ]
        )
        for n in range(1, 13):
            groups = defaultdict(list)
            for z in itertools.product("AB", repeat=n):
                s = "".join(z)
                a, d, t = solve(s)
                sc = vector(s) + vector(s[::-1])
                writer.writerow([s, a, *sc, " ".join(d), " ".join(t)])
                groups[inventory(s), sc].append((s, a))
            hits = [v for v in groups.values() if len(set(a for s, a in v)) > 1]
            print(n, len(groups), len(hits), hits[:2], flush=True)


if __name__ == "__main__":
    main()
