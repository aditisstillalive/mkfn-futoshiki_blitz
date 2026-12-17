"""Seeded Futoshiki generator following the bounty's recipe for hidden puzzles.

random Latin square -> inequalities read off some neighbour pairs, some givens
-> givens added until unique -> clues removed one at a time (random order) while unique.

usage: python3 tools/gen.py SEED COUNT SIZES P_INEQ P_GIVEN [minimal|keep] > file.in
  SIZES like 8 or 5-8; P_INEQ = share of neighbour pairs with an inequality;
  P_GIVEN = share of cells given at the start.
"""
import random
import sys


def latin(n, rng):
    g = [0] * (n * n)
    rowu = [0] * n
    colu = [0] * n

    def fill(i):
        if i == n * n:
            return True
        r, c = divmod(i, n)
        vals = list(range(1, n + 1))
        rng.shuffle(vals)
        for v in vals:
            b = 1 << v
            if rowu[r] & b or colu[c] & b:
                continue
            g[i] = v
            rowu[r] |= b
            colu[c] |= b
            if fill(i + 1):
                return True
            rowu[r] &= ~b
            colu[c] &= ~b
        return False

    fill(0)
    return g


def count(n, cells, ineqs, limit=2):
    """Count solutions up to limit; independent plain candidate search (forward checking
    with inequality bounds through empty cells). Returns (count, first solution)."""
    nn = n * n
    full = (1 << n) - 1
    lt = [[] for _ in range(nn)]  # (other, other_is_larger)
    for a, b in ineqs:
        lt[a].append((b, True))
        lt[b].append((a, False))
    peers = []
    for i in range(nn):
        r, c = divmod(i, n)
        peers.append([r * n + k for k in range(n) if k != c] + [k * n + c for k in range(n) if k != r])
    res = [0, None]

    def reduce(dom):
        changed = True
        while changed:
            changed = False
            for i in range(nn):
                m = dom[i]
                if m == 0:
                    return False
                if m & (m - 1) == 0:
                    for p in peers[i]:
                        if dom[p] & m:
                            dom[p] &= ~m
                            changed = True
                            if not dom[p]:
                                return False
                for o, bigger in lt[i]:
                    if bigger:  # dom[o] > dom[i]: o above min(i)
                        lo = (m & -m).bit_length()
                        nd = dom[o] & ~((1 << lo) - 1)
                    else:  # dom[o] < dom[i]: o below max(i)
                        hi = m.bit_length()
                        nd = dom[o] & ((1 << (hi - 1)) - 1)
                    if nd != dom[o]:
                        dom[o] = nd
                        changed = True
                        if not nd:
                            return False
        return True

    def rec(dom):
        if res[0] >= limit:
            return
        if not reduce(dom):
            return
        best, bc = -1, 99
        for i in range(nn):
            k = bin(dom[i]).count("1")
            if 1 < k < bc:
                best, bc = i, k
        if best < 0:
            res[0] += 1
            if res[1] is None:
                res[1] = [m.bit_length() for m in dom]
            return
        m = dom[best]
        while m:
            b = m & -m
            m ^= b
            d = dom[:]
            d[best] = b
            rec(d)

    dom = [full] * nn
    for i, v in enumerate(cells):
        if v:
            dom[i] = 1 << (v - 1)
    rec(dom)
    return res[0], res[1]


def fast_count(n, cells, ineqs, limit=2):
    """Faster solution count for the minimisation loop: fixed-point propagation with singles,
    inequality bounds and hidden singles, then branch on the fewest candidates."""
    nn = n * n
    full = (1 << n) - 1
    units = [list(range(r * n, r * n + n)) for r in range(n)] + [list(range(c, nn, n)) for c in range(n)]
    peers = [[j for j in units[i // n] + units[n + i % n] if j != i] for i in range(nn)]

    def prop(d):
        while True:
            ch = False
            for i in range(nn):
                m = d[i]
                if m and not m & (m - 1):
                    for p in peers[i]:
                        if d[p] & m:
                            d[p] &= ~m
                            if not d[p]:
                                return False
                            ch = True
            for a, b in ineqs:
                hb = d[b].bit_length()
                na = d[a] & ((1 << (hb - 1)) - 1)
                la = (d[a] & -d[a]).bit_length()
                nb = d[b] & ~((1 << la) - 1)
                if not na or not nb:
                    return False
                if na != d[a] or nb != d[b]:
                    d[a], d[b] = na, nb
                    ch = True
            for u in units:
                once = twice = 0
                for c in u:
                    twice |= once & d[c]
                    once |= d[c]
                if once != full:
                    return False
                uniq = once & ~twice
                for c in u:
                    y = d[c] & uniq
                    if y and y != d[c]:
                        if y & (y - 1):
                            return False
                        d[c] = y
                        ch = True
            if not ch:
                return True

    found = [0]

    def rec(d):
        if not prop(d):
            return
        best, bc = -1, 99
        for i in range(nn):
            k = bin(d[i]).count("1")
            if 1 < k < bc:
                best, bc = i, k
        if best < 0:
            found[0] += 1
            return
        m = d[best]
        while m and found[0] < limit:
            b = m & -m
            m ^= b
            e = d[:]
            e[best] = b
            rec(e)

    rec([1 << (v - 1) if v else full for v in cells])
    return found[0]


def make(n, rng, p_ineq, p_given, minimal=True):
    sol = latin(n, rng)
    pairs = []
    for r in range(n):
        for c in range(n):
            i = r * n + c
            if c + 1 < n:
                pairs.append((i, i + 1))
            if r + 1 < n:
                pairs.append((i, i + n))
    ineqs = []
    for a, b in pairs:
        if rng.random() < p_ineq:
            ineqs.append((a, b) if sol[a] < sol[b] else (b, a))
    cells = [v if rng.random() < p_given else 0 for v in sol]
    while True:
        k, other = count(n, cells, ineqs)
        if k == 1:
            break
        diff = [i for i in range(n * n) if other[i] != sol[i]] if other != sol else []
        if not diff:
            # first found equals sol; find a second solution differing
            diff = [i for i in range(n * n) if not cells[i]]
        i = rng.choice(diff)
        cells[i] = sol[i]
    if minimal:
        clues = [("g", i) for i in range(n * n) if cells[i]] + [("q", q) for q in range(len(ineqs))]
        rng.shuffle(clues)
        dropped = set()
        for kind, x in clues:
            if kind == "g":
                v = cells[x]
                cells[x] = 0
                if fast_count(n, cells, [q for j, q in enumerate(ineqs) if j not in dropped]) != 1:
                    cells[x] = v
            else:
                dropped.add(x)
                if fast_count(n, cells, [q for j, q in enumerate(ineqs) if j not in dropped]) != 1:
                    dropped.discard(x)
        ineqs = [q for j, q in enumerate(ineqs) if j not in dropped]
    k, first = count(n, cells, ineqs)  # independent re-check of the finished puzzle
    assert k == 1 and first == sol, "generator: puzzle not unique"
    return cells, ineqs, sol


def fmt(n, cells, ineqs):
    lines = ["%d %d" % (n, len(ineqs))]
    for r in range(n):
        lines.append(" ".join(str(v) for v in cells[r * n:(r + 1) * n]))
    for a, b in ineqs:
        lines.append("%d %d %d %d" % (a // n, a % n, b // n, b % n))
    return lines


def main():
    seed, cnt, sizes, p_ineq, p_given = sys.argv[1:6]
    minimal = (sys.argv[6] if len(sys.argv) > 6 else "minimal") == "minimal"
    rng = random.Random(int(seed))
    lo, _, hi = sizes.partition("-")
    lo = int(lo)
    hi = int(hi or lo)
    out = [str(int(cnt))]
    for _ in range(int(cnt)):
        n = rng.randint(lo, hi)
        cells, ineqs, _ = make(n, rng, float(p_ineq), float(p_given), minimal)
        out += fmt(n, cells, ineqs)
    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
