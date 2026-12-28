"""Reproduce the two binary examples, minimality search and packet tests."""

from collections import Counter, defaultdict
import csv
from pathlib import Path
from scores import vector
from exact import inventory, solve
from functools import lru_cache

X, Y = "AABAABBBABBA", "AABABBBAABBA"


@lru_cache(None)
def trees(w):
    # All parse trees, retaining duplicates (Catalan-many entries).
    if len(w) == 1:
        return (frozenset(),)
    return tuple(
        a | b | {w}
        for j in range(1, len(w))
        for a in trees(w[:j])
        for b in trees(w[j:])
    )


def signature(w):
    return inventory(w), vector(w), vector(w[::-1])


def main():
    for x, y in [("AAAABBABBBA", "ABBBAAAABBA"), (X, Y)]:
        for w in [x, y]:
            v = trees(w)
            a = min(map(len, v))
            assert a == solve(w)[0]
            print(w, len(v), a, vector(w), vector(w[::-1]))
            trees.cache_clear()
        assert inventory(x) == inventory(y) and vector(x) == vector(y)
    assert signature(X) == signature(Y)
    assert Counter(X[i : i + 3] for i in range(10)) == Counter(
        Y[i : i + 3] for i in range(10)
    )
    for m in range(1, 11):
        u, v = [
            "".join(
                chr(256 + 4 * i + 2)
                + w.translate(
                    str.maketrans({"A": chr(256 + 4 * i), "B": chr(256 + 4 * i + 1)})
                )
                + chr(256 + 4 * i + 3)
                for i in range(m)
            )
            for w in (X, Y)
        ]
        assert signature(u) == signature(v)
        assert vector(u) == (6 * m, 9 * m, 10 * m, 11 * m - 1, 11 * m - 1)
        assert vector(u[::-1]) == (7 * m, 9 * m, 10 * m, 11 * m - 1, 11 * m - 1)
    g = defaultdict(set)
    h = defaultdict(set)
    rows = list(
        csv.DictReader(
            open(Path(__file__).resolve().parents[1] / "data" / "binary.csv")
        )
    )
    assert len(set(i["word"] for i in rows)) == len(rows) == 8190
    for i in rows:
        s = i["word"]
        assert 1 <= len(s) <= 12 and set(s) <= set("AB")
        a = int(i["ASI"])
        assert a == solve(s)[0]
        inv, f, r = signature(s)
        assert f + r == tuple(
            int(i[p + k])
            for p in ("", "rev")
            for k in ("LZ76", "LZ77", "LZW", "RePair", "Sequitur")
        )
        d = i["dictionary"].split()
        toks = i["segmentation"].split()
        assert "".join(toks) == s and len(d) + len(toks) - 1 == a
        available = set(s)
        for word in d:
            assert any(
                word[:j] in available and word[j:] in available
                for j in range(1, len(word))
            )
            available.add(word)
        assert set(toks) <= available
        g[len(s), inv, f].add(a)
        h[len(s), inv, f, r].add(a)
    for G in [g, h]:
        print(
            "varying ASI groups by length:", Counter(i[0] for i in G if len(G[i]) > 1)
        )


if __name__ == "__main__":
    main()
