"""Check both extended examples, tie choices and shortest lengths."""

import csv
from pathlib import Path

D = Path(__file__).resolve().parents[1] / "data"
from scores import vector
from exact import solve, inventory
from functools import lru_cache
from itertools import product, combinations
from collections import Counter, defaultdict


def extra(s):
    """Greedy non-overlapping LZ77 followed by LZ78 with final fragment."""
    i = a = 0
    while i < len(s):
        j = i + 1
        while j <= len(s) and s[i:j] in s[:i]:
            j += 1
        i = max(i + 1, j - 1)
        a += 1
    i = b = 0
    d = set()
    while i < len(s):
        j = i + 1
        while j <= len(s) and s[i:j] in d:
            j += 1
        d.add(s[i:j])
        i = j
        b += 1
    return a, b


def rep(s, c="C"):
    """All choices of a most frequent digram, replacing disjoint copies left to right."""
    f = {s[i : i + 2]: s.count(s[i : i + 2]) for i in range(len(s) - 1)}
    k = max(f.values(), default=0)
    if k < 2:
        return {len(s) - 1}
    return {
        1 + t
        for p, n in f.items()
        if n == k
        for t in rep(s.replace(p, c), chr(ord(c) + 1))
    }


def flip(s):
    return s.translate(str.maketrans("AB", "BA"))


def canon(s):
    return min(s, s[::-1], flip(s), flip(s[::-1]))


@lru_cache(None)
def cost(s):
    return solve(s)[0]


def asi(s):
    return cost(canon(s))


X, Y, U, V, P, Q, H, J = (
    "AABAABBBABBA AABABBBAABBA AABAAABBAABA AABAABABABAA ABBAAABAAAAAABA ABABABAABAAAAAA AABAABBBBABBBA AABBBBAABABBBA".split()
)


def full(s):
    return vector(s) + extra(s)


assert (
    inventory(H) == inventory(J)
    and full(H) == full(J)
    and full(H[::-1]) == full(J[::-1])
)
assert (asi(H), asi(J), asi(P), asi(Q)) == (8, 9, 8, 9)
with (D / "extended.csv").open("w", newline="") as out:
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(
        [
            "word",
            "direction",
            "LZ76",
            "LZ77",
            "LZW",
            "RePair",
            "Sequitur",
            "LZ77_disjoint",
            "LZ78",
            "all_RePair_costs",
            "ASI",
        ]
    )
    for w in (X, Y, U, V, P, Q, H, J):
        for direction, t in [("forward", w), ("reverse", w[::-1])]:
            writer.writerow(
                [w, direction, *full(t), " ".join(map(str, sorted(rep(t)))), asi(t)]
            )
for w in (X, Y, U, V, P, Q, H, J):
    print(w, asi(w), [(full(a), rep(a)) for a in [w, w[::-1]]])
print("inv", inventory(H) == inventory(J))
for w in (P, Q):
    for m in (1, 2, 7):
        s = "".join(
            chr(100 + i * 4)
            + w.replace("A", chr(101 + i * 4)).replace("B", chr(102 + i * 4))
            + chr(103 + i * 4)
            for i in range(m)
        )
        print(w, m, full(s), full(s[::-1]))


def dominates(a, b):
    return all(i > j for i, j in zip(a, b))


assert Counter(P) == Counter(Q)
for a, b in [(P, Q), (P[::-1], Q[::-1])]:
    assert dominates(full(a)[:6], full(b)[:6]) and min(rep(a)) > max(rep(b))
    assert full(a)[6] >= full(b)[6]
# Only one of two complementary composition classes is needed.
# Equal keys or strict dominance are tested before expensive exact solves.
for n in range(2, 15):
    g = defaultdict(list)
    pairs = set()
    rob = set()
    col = []
    for a in product("AB", repeat=n):
        s = "".join(a)
        if s.count("A") < n / 2:
            continue
        t = s[::-1]
        f = full(s)
        b = full(t)
        g[s.count("A")].append((s, f[:5] + b[:5], f[5], b[5]))
        key = inventory(s), f, b
        for other in g[key]:
            if asi(s) != asi(other):
                col.append((s, other))
        g[key].append(s)
    for k in range(n // 2, n + 1):
        for (s, a, c, d), (t, b, e, f) in combinations(g[k], 2):
            if a[0] == b[0]:
                continue
            if a[0] < b[0]:
                s, t, a, b, c, d, e, f = t, s, b, a, e, f, c, d
            if not dominates(a, b):
                continue
            if n > 12 and (c <= e or d <= f):
                continue
            if asi(s) >= asi(t):
                continue
            pairs.add(
                min(
                    (s, t),
                    (s[::-1], t[::-1]),
                    (flip(s), flip(t)),
                    (flip(s[::-1]), flip(t[::-1])),
                )
            )
            if (
                c > e
                and d > f
                and min(rep(s)) > max(rep(t))
                and min(rep(s[::-1])) > max(rep(t[::-1]))
            ):
                rob.add((s, t))
    assert bool(col) == (n == 14)
    assert not rob
    if n <= 12:
        assert pairs == ({(U, V)} if n == 12 else set())
    print(
        "length",
        n,
        "extended collisions",
        len(col),
        "strict classes",
        len(pairs) if n <= 12 else "not tested",
        "robust reversals",
        len(rob),
    )
# Count trees exactly by aggregating equal sets of internal words as bit masks.
out = (D / "trees15.csv").open("w", newline="")
writer = csv.writer(out, lineterminator="\n")
writer.writerow(["word", "distinct_internal_words", "tree_count"])
for w in [P, Q]:
    ids = {
        s: i
        for i, s in enumerate(set(w[a:b] for a in range(15) for b in range(a + 2, 16)))
    }

    @lru_cache(None)
    def trees(w):
        if len(w) == 1:
            return Counter({0: 1})
        d = Counter()
        m = 1 << ids[w]
        for i in range(1, len(w)):
            for a, n in trees(w[:i]).items():
                for b, k in trees(w[i:]).items():
                    d[a | b | m] += n * k
        return d

    h = Counter()
    for a, n in trees(w).items():
        h[a.bit_count()] += n
    print(w, sum(h.values()), min(h), h[min(h)])
    assert sum(h.values()) == 2674440 and (min(h), h[min(h)]) == (
        (8, 28) if w == P else (9, 4458)
    )
    for k, v in sorted(h.items()):
        writer.writerow([w, k, v])
out.close()
