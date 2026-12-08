#!/usr/bin/env python3
"""
Verification of the counterexample to Conjecture 2 of
  S. Lukaszyk, P. Masierak, "Assembly Theory: Optimal Joint Assembly Spaces
  and Assembly Space Energy", Mathematics 2026, 14, 2950,
  doi:10.3390/math14162950.

Conjecture 2: every ensemble of two targets that admits a SOJAS satisfies
|MOJAS| = |SOJAS|.

Unary case: a string is identified with its length and the order of the two
parents is disregarded.

Definitions used here
  * An optimal assembly plan of N is a shortest addition chain for N equipped
    with one decomposition s = a + b (a, b in the chain) for every term s > 1,
    such that every term is an ancestor of N.
  * The formation history of a step vertex is defined recursively: the term it
    carries together with the formation histories of its two parents.
  * In a union of two optimal plans, two step vertices are identified if and
    only if they share a formation history.
  * |MOJAS| is the minimum size of such a union over all pairs of optimal plans.
  * A union is clash-free if no term is carried by two step vertices with
    different formation histories. |SOJAS| is the minimum size of a clash-free
    union; a SOJAS does not exist if no union is clash-free.

Usage:  python3 verify_conjecture_2.py [NMAX]      (default NMAX = 83)
The script prints the detailed analysis of the pair {77, 83} and then scans
all unary pairs 2 <= m < n <= NMAX for |MOJAS| != |SOJAS|.
No external packages are required.
"""
import itertools
import sys
import time


def shortest_chains(n):
    """All shortest addition chains for n, as increasing tuples starting at 1."""
    if n == 1:
        return 0, [(1,)]
    length = max(1, (n - 1).bit_length())      # doubling bound
    while True:
        found = []

        def dfs(chain):
            last = chain[-1]
            if last == n:
                found.append(tuple(chain))
                return
            if len(chain) - 1 == length:
                return
            remaining_after = length - len(chain)
            candidates = set()
            for i, a in enumerate(chain):
                for b in chain[i:]:
                    s = a + b
                    if last < s <= n and (s << remaining_after) >= n:
                        candidates.add(s)
            for s in sorted(candidates):
                chain.append(s)
                dfs(chain)
                chain.pop()

        dfs([1])
        if found:
            return length, found
        length += 1


# Formation histories are interned as integers: HIST[(term, h1, h2)] -> id,
# where h1 <= h2 are the ids of the parents (0 denotes the basic symbol 1).
HIST = {}
TERM = {}        # id -> term carried
PARENTS = {}     # id -> (parent id, parent id)
ANCESTORS = {}   # id -> frozenset of ids of the vertex and all its step ancestors


def history_id(term, h1, h2):
    key = (term, min(h1, h2), max(h1, h2))
    if key not in HIST:
        new = len(HIST) + 1
        HIST[key] = new
        TERM[new] = term
        PARENTS[new] = (key[1], key[2])
        anc = {new}
        if h1:
            anc |= ANCESTORS[h1]
        if h2:
            anc |= ANCESTORS[h2]
        ANCESTORS[new] = frozenset(anc)
    return HIST[key]


def optimal_plans(n):
    """All optimal assembly plans of n as frozensets of formation-history ids."""
    length, chains = shortest_chains(n)
    plans = set()
    for chain in chains:
        terms = set(chain)
        options = [[(a, s - a) for a in chain if a <= s - a and (s - a) in terms]
                   for s in chain[1:]]
        for choice in itertools.product(*options):
            hid = {1: 0}
            for s, (a, b) in zip(chain[1:], choice):
                hid[s] = history_id(s, hid[a], hid[b])
            ids = frozenset(hid[s] for s in chain[1:])
            if ANCESTORS[hid[n]] == ids:        # every term is an ancestor of n
                plans.add(ids)
    def order(plan):
        # display order: plans doubling longest first, then by increasing terms
        terms = sorted(TERM[i] for i in plan)
        return [-t for t in terms[1:3]] + terms
    return length, len(chains), sorted(plans, key=order)


def clashes(plan_a, plan_b):
    """Terms carried in both plans by vertices with different histories."""
    by_term = {TERM[i]: i for i in plan_a}
    return sorted(TERM[i] for i in plan_b
                  if TERM[i] in by_term and by_term[TERM[i]] != i)


def plan_text(plan, label=None):
    label = label or (lambda i: str(TERM[i]) if i else "1")
    steps = sorted(plan, key=lambda i: (TERM[i], i))
    return ", ".join(f"{label(i)}={label(PARENTS[i][0])}+{label(PARENTS[i][1])}"
                     for i in steps)


def union_labels(union):
    """Label copies of the same term as 17a, 17b, ..."""
    groups = {}
    for i in union:
        groups.setdefault(TERM[i], []).append(i)
    names = {}
    for term, ids in groups.items():
        if len(ids) > 1:
            for k, i in enumerate(sorted(ids)):
                names[i] = f"{term}{'abcdefgh'[k]}"
    return lambda i: "1" if i == 0 else names.get(i, str(TERM[i]))


def analyse_pair(m, n, plans_m, plans_n):
    """Return (MASI, SASI or None, list of minimal unions, list of minimal clash-free unions)."""
    best = best_cf = None
    minimal, minimal_cf = [], []
    for a in plans_m:
        for b in plans_n:
            size = len(a | b)
            if best is None or size < best:
                best, minimal = size, [(a, b)]
            elif size == best:
                minimal.append((a, b))
            if (best_cf is None or size <= best_cf) and not clashes(a, b):
                if best_cf is None or size < best_cf:
                    best_cf, minimal_cf = size, [(a, b)]
                else:
                    minimal_cf.append((a, b))
    return best, best_cf, minimal, minimal_cf


def report_pair(m, n):
    lm, cm, pm = optimal_plans(m)
    ln, cn, pn = optimal_plans(n)
    print(f"PAIR T = {{{m}, {n}}}")
    print(f"ASI({m}) = {lm}: {cm} shortest addition chains, {len(pm)} optimal plans")
    for k, p in enumerate(pm, 1):
        print(f"  P{k}: {plan_text(p)}")
    print(f"ASI({n}) = {ln}: {cn} shortest addition chains, {len(pn)} optimal plans")
    for k, p in enumerate(pn, 1):
        print(f"  Q{k}: {plan_text(p)}")
    print()
    print("All pairings: identified step vertices | clashes | size of the union")
    for i, a in enumerate(pm, 1):
        for j, b in enumerate(pn, 1):
            shared = sorted(TERM[x] for x in a & b)
            print(f"  P{i} u Q{j}: identified {shared} | clashes {clashes(a, b)} "
                  f"| size {len(a | b)}")
    masi, sasi, minimal, minimal_cf = analyse_pair(m, n, pm, pn)
    print()
    print(f"|MOJAS| = {masi}, attained by {len(minimal)} unions")
    for k, (a, b) in enumerate(minimal, 1):
        lab = union_labels(a | b)
        print(f"  MOJAS {k}:")
        print(f"    plan of {m}: {plan_text(a, lab)}")
        print(f"    plan of {n}: {plan_text(b, lab)}")
        copies = {}
        for x in a | b:
            copies.setdefault(TERM[x], []).append(x)
        for term, ids in sorted(copies.items()):
            if len(ids) > 1:
                info = ", ".join(f"{lab(x)} assembled in {len(ANCESTORS[x])} steps"
                                 for x in sorted(ids))
                print(f"    copies of {term}: {info}")
    if sasi is None:
        print("no SOJAS exists")
    else:
        print(f"|SOJAS| = {sasi}, attained by {len(minimal_cf)} unions")
        for k, (a, b) in enumerate(minimal_cf, 1):
            print(f"  SOJAS {k}:")
            print(f"    plan of {m}: {plan_text(a)}")
            print(f"    plan of {n}: {plan_text(b)}")
    print()
    return masi, sasi


def casi_pair(m, n):
    """|COJAS| of the unary pair m < n: length of a shortest addition sequence
    containing both m and n, by iterative deepening over increasing chains."""
    length = max(1, (n - 1).bit_length())
    while True:
        witness = []

        def dfs(chain):
            last = chain[-1]
            if last == n:
                if m in chain:
                    witness.append(tuple(chain))
                    return True
                return False
            if len(chain) - 1 == length:
                return False
            if last > m and m not in chain:
                return False
            remaining_after = length - len(chain)
            candidates = set()
            for i, a in enumerate(chain):
                for b in chain[i:]:
                    s = a + b
                    if last < s <= n and (s << remaining_after) >= n:
                        candidates.add(s)
            for s in sorted(candidates, reverse=True):
                chain.append(s)
                if dfs(chain):
                    return True
                chain.pop()
            return False

        if dfs([1]):
            return length, witness[0]
        length += 1


def scan(nmax):
    """All pairs 2 <= m < n <= nmax with |MOJAS| != |SOJAS| (or without a SOJAS)."""
    plans = {n: optimal_plans(n)[2] for n in range(2, nmax + 1)}
    asi = {n: len(next(iter(plans[n]))) for n in plans}
    print(f"SCAN of all unary pairs 2 <= m < n <= {nmax}")
    print(f"optimal plans enumerated: {sum(len(p) for p in plans.values())}")
    hits = []
    for m in range(2, nmax + 1):
        pm = plans[m]
        for n in range(m + 1, nmax + 1):
            pn = plans[n]
            # pass 1: maximum number of identified step vertices
            row_max = [max(len(a & b) for b in pn) for a in pm]
            top = max(row_max)
            # pass 2: is some maximal pairing clash-free?
            clash_free = False
            for a, r in zip(pm, row_max):
                if r != top:
                    continue
                for b in pn:
                    if len(a & b) == top and not clashes(a, b):
                        clash_free = True
                        break
                if clash_free:
                    break
            if not clash_free:
                masi, sasi, minimal, minimal_cf = analyse_pair(m, n, pm, pn)
                hits.append((m, n, masi, sasi, len(minimal), len(minimal_cf)))
    print(f"pairs examined: {(nmax - 1) * (nmax - 2) // 2}")
    print(f"pairs with |MOJAS| != |SOJAS| or without a SOJAS: {len(hits)}")
    for m, n, masi, sasi, nm, ns in hits:
        s = "no SOJAS" if sasi is None else f"|SOJAS| = {sasi} ({ns} unions)"
        print(f"  {{{m}, {n}}}: ASI = {asi[m]}, {asi[n]}; "
              f"|MOJAS| = {masi} ({nm} unions); {s}")
    return hits


if __name__ == "__main__":
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 83
    t0 = time.time()
    print("Counterexample to Conjecture 2 of Lukaszyk & Masierak, "
          "Mathematics 2026, 14, 2950")
    print("=" * 78)
    masi, sasi = report_pair(77, 83)
    assert (masi, sasi) == (13, 14), "unexpected result for {77, 83}"
    casi, chain = casi_pair(77, 83)
    print(f"|COJAS| = {casi}; a shortest addition sequence: {', '.join(map(str, chain))}")
    assert casi == 10, "unexpected |COJAS| for {77, 83}"
    print()
    print("=" * 78)
    scan(nmax)
    print("=" * 78)
    print(f"done in {time.time() - t0:.0f} s")
