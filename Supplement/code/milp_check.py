import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import lil_matrix


def solve(s, banned=()):
    # Allow overlapping occurrences here. The path constraints select disjoint blocks.
    n = len(s)
    words = sorted(
        {
            s[i:j]
            for i in range(n)
            for j in range(i + 2, n + 1)
            if s.find(s[i:j], i + 1) >= 0 and s[i:j] not in banned
        },
        key=lambda w: (len(w), w),
    )
    edges = [
        (i, j, s[i:j])
        for i in range(n)
        for j in range(i + 1, n + 1)
        if j == i + 1 or s[i:j] in words
    ]
    splits = [
        (w, w[:i], w[i:])
        for w in words
        for i in range(1, len(w))
        if w[:i] not in banned and w[i:] not in banned
    ]
    off = len(edges)
    K = off + len(splits)
    W = {w: i + K for i, w in enumerate(words)}
    N = K + len(words)
    A = lil_matrix((n + 1 + len(words), N))
    R = np.zeros(A.shape[0])
    R[0] = 1
    R[n] = -1
    rows = []
    for col, (i, j, w) in enumerate(edges):
        A[i, col] = 1
        A[j, col] = -1
        if len(w) > 1:
            rows.append((col, W[w]))
    for col, (w, a, b) in enumerate(splits, off):
        A[n + 1 + W[w] - K, col] = 1
        for x in set([a, b]):
            if len(x) > 1:
                rows.append((col, W[x]))
    for i, w in enumerate(words):
        A[n + 1 + i, W[w]] = -1
    B = lil_matrix((len(rows), N))
    for i, (l, r) in enumerate(rows):
        B[i, l] = 1
        B[i, r] = -1
    c = np.ones(N)
    c[off:K] = 0
    sol = milp(
        c,
        integrality=np.r_[np.zeros(K), np.ones(len(W))],
        bounds=Bounds(0, 1),
        constraints=[
            LinearConstraint(A.tocsr(), R, R),
            LinearConstraint(B.tocsr(), -np.inf, 0),
        ],
        options={"mip_rel_gap": 0},
    )
    assert sol.success and abs(sol.fun - sol.mip_dual_bound) < 1e-6
    return round(sol.fun) - 1, round(sol.mip_dual_bound) - 1


if __name__ == "__main__":
    import csv, pathlib, sys

    D = pathlib.Path(__file__).resolve().parents[1] / "data"
    for row in csv.DictReader(open(D / "M2b.csv")):
        if "--all" not in sys.argv and int(row["k"]) not in {
            "B05_M_jannaschii": (680, 706, 787),
            "A05_D_rerio": (303, 882),
        }.get(row["source"], ()):
            continue
        a, b = solve(row["sequence"])
        print(row["source"], row["k"], a, b, flush=True)
        assert a == b == int(row["ASI"])
