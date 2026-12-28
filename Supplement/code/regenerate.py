"""Recreate and compare each shuffle, using the original traversal and RNG order."""

import random, csv, hashlib
from collections import Counter
from pathlib import Path

D = Path(__file__).resolve().parents[1] / "data"


def shuffle_klet(seq: str, k: int, rng: random.Random) -> str:
    """Preserve k-mer counts and both terminal (k-1)-mers."""
    m = k - 1
    if len(seq) <= k:
        return seq
    edges: dict[str, list[str]] = {}
    for i in range(len(seq) - m):
        edges.setdefault(seq[i : i + m], []).append(seq[i + 1 : i + 1 + m])
    root = seq[-m:]
    in_tree, last_edge = {root}, {}
    for start in edges:
        if start in in_tree:
            continue
        nxt: dict[str, int] = {}
        v = start
        while v not in in_tree:
            nxt[v] = rng.randrange(len(edges[v]))
            v = edges[v][nxt[v]]
        v = start
        while v not in in_tree:
            in_tree.add(v)
            last_edge[v] = nxt[v]
            v = edges[v][nxt[v]]
    order = {}
    for v, succ in edges.items():
        if v in last_edge:
            keep = succ[last_edge[v]]
            rest = succ[: last_edge[v]] + succ[last_edge[v] + 1 :]
            rng.shuffle(rest)
            order[v] = rest + [keep]
        else:
            rest = succ[:]
            rng.shuffle(rest)
            order[v] = rest
    out, v, pos = [seq[:m]], seq[:m], Counter()
    for _ in range(len(seq) - m):
        nxt = order[v][pos[v]]
        pos[v] += 1
        out.append(nxt[-1])
        v = nxt
    return "".join(out)


if __name__ == "__main__":
    with (D / "M2b.csv").open() as f:
        samples = {(i["source"], int(i["k"])): i["sequence"] for i in csv.DictReader(f)}
    assert len(samples) == 28000
    with (D / "sources.csv").open() as f:
        for i in csv.DictReader(f):
            u = i["source"]
            seed = int.from_bytes(
                hashlib.sha256(("null|" + u + "|M2b").encode()).digest()[:4], "little"
            )
            assert seed == int(i["seed"])
            rng = random.Random(seed)
            for k in range(1000):
                s = shuffle_klet(i["sequence"], 3, rng)
                assert samples.pop((u, k)) == s, (u, k)
    assert not samples
    print("All 28,000 sequences match by source and zero-based index.")
