"""Scoring conventions adapted from project baselines.py and features3.py."""

from collections import Counter


def lz76(s: str) -> int:
    """Kaspar-Schuster LZ76 count."""
    n = len(s)
    if n < 2:
        return n
    c, i, k, l, k_max = 1, 0, 1, 1, 1
    while True:
        if s[i + k - 1] == s[l + k - 1]:
            k += 1
            if l + k > n:
                c += 1
                break
        else:
            k_max = max(k, k_max)
            i += 1
            if i == l:
                c += 1
                l += k_max
                if l + 1 > n:
                    break
                i, k, k_max = 0, 1, 1
            else:
                k = 1
    return c


def repair(s: str) -> tuple[int, int]:
    """Disjoint pair frequency, earliest occurrence breaks ties."""
    seq = list(s)
    rules = 0
    next_symbol = 0
    while len(seq) > 1:
        counts: dict[tuple, int] = {}
        first: dict[tuple, int] = {}
        last_end: dict[tuple, int] = {}
        for i in range(len(seq) - 1):
            p = (seq[i], seq[i + 1])
            if last_end.get(p, -1) <= i:  # Count AA only once in AAA.
                counts[p] = counts.get(p, 0) + 1
                last_end[p] = i + 2
                first.setdefault(p, i)
        best = max(counts, key=lambda p: (counts[p], -first[p]))
        if counts[best] < 2:
            break
        sym = ("R", next_symbol)
        next_symbol += 1
        rules += 1
        out, i = [], 0
        while i < len(seq):
            if i + 1 < len(seq) and (seq[i], seq[i + 1]) == best:
                out.append(sym)
                i += 2
            else:
                out.append(seq[i])
                i += 1
        seq = out
    return rules, len(seq)


def repair_size(s: str) -> int:
    """Number of binary joins in this Re-Pair grammar."""
    rules, m = repair(s)
    return rules + m - 1


def lz77(s: str) -> int:
    i, n, c = 0, len(s), 0
    while i < n:
        best = 0
        for j in range(i):
            m = 0
            while i + m < n and s[j + m] == s[i + m]:
                m += 1
            best = max(best, m)
        i += max(best, 1)
        c += 1
    return c


def sequitur(s: str) -> tuple[int, int]:
    """Online digram replacement and rule utility to a fixed point."""
    rules: dict[int, list] = {0: []}
    next_id = 1
    for c in s:
        rules[0].append(c)
        while True:
            seen: dict[tuple, tuple[int, int]] = {}
            found = None
            for r, rhs in rules.items():
                for p in range(len(rhs) - 1):
                    d = (rhs[p], rhs[p + 1])
                    if d in seen:
                        r0, p0 = seen[d]
                        if r0 == r and p0 == p - 1:
                            continue
                        found = (d, (r0, p0), (r, p))
                        break
                    seen[d] = (r, p)
                if found:
                    break
            if found:
                d, o1, o2 = found
                existing = next(
                    (r for r, rhs in rules.items() if r != 0 and rhs == list(d)), None
                )
                if existing is not None:
                    for r, p in sorted(
                        [o for o in (o1, o2) if o[0] != existing],
                        key=lambda o: (o[0], -o[1]),
                    ):
                        rules[r][p : p + 2] = [("R", existing)]
                else:
                    new = next_id
                    next_id += 1
                    rules[new] = list(d)
                    for r, p in sorted([o1, o2], key=lambda o: (o[0], -o[1])):
                        rules[r][p : p + 2] = [("R", new)]
                continue
            uses = Counter(
                sym[1]
                for rhs in rules.values()
                for sym in rhs
                if isinstance(sym, tuple)
            )
            once = next((r for r in rules if r != 0 and uses[r] == 1), None)
            if once is None:
                break
            body = rules.pop(once)
            for rhs in rules.values():
                for p, sym in enumerate(rhs):
                    if sym == ("R", once):
                        rhs[p : p + 1] = body
                        break
    n_rules = len(rules) - 1
    size = sum(len(rhs) - 1 for r, rhs in rules.items() if r != 0) + len(rules[0]) - 1
    return n_rules, size


def lzw(s):
    """Output code count. Single-symbol initial dictionary, no resets."""
    d = set(s)
    t = ""
    n = 0
    for ch in s:
        if t + ch in d:
            t += ch
        else:
            d.add(t + ch)
            n += 1
            t = ch
    return n + bool(t)


def vector(s):
    return lz76(s), lz77(s), lzw(s), repair_size(s), sequitur(s)[1]
