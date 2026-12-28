"""Small exact solver. Only repeated, disjoint words can be shared."""

from collections import Counter


def inventory(s):
    out = []
    for k in range(1, len(s) + 1):
        a = Counter(s[i : i + k] for i in range(len(s) - k + 1))
        if k > 1 and max(a.values()) == 1:
            break
        out.extend((w, n, s.count(w)) for w, n in sorted(a.items()) if k == 1 or n > 1)
    return tuple(out)


def solve(s):
    words = [w for w, n, d in inventory(s) if len(w) > 1 and d >= 2]
    best = len(s) - 1, (), tuple(s)

    def walk(i, D):
        nonlocal best
        if len(D) >= best[0]:
            return
        if i == len(words):
            # Optimal segmentation over the selected dictionary.
            dp = [()] + [None] * len(s)
            for j in range(len(s)):
                if dp[j] is None:
                    continue
                for w in [s[j]] + D:
                    if s.startswith(w, j):
                        e = j + len(w)
                        if dp[e] is None or len(dp[e]) > len(dp[j]) + 1:
                            dp[e] = dp[j] + (w,)
            cost = len(D) + len(dp[-1]) - 1
            if cost < best[0]:
                best = cost, tuple(D), dp[-1]
            return
        walk(i + 1, D)
        w = words[i]
        if any(
            (j == 1 or w[:j] in D) and (len(w) - j == 1 or w[j:] in D)
            for j in range(1, len(w))
        ):
            walk(i + 1, D + [w])

    walk(0, [])
    return best
