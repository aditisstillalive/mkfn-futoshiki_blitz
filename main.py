"""Futoshiki Blitz solver: bitmask domains, queue-driven propagation, MRV search.

Reads the batch from $MAKEFUN_INPUT_DIR (default /input)/<id>.in and writes the
solved grids to $MAKEFUN_OUTPUT_DIR (default /output)/<id>.out.
Run by hand as `python3 main.py file.in` (or with stdin) to print the grids.
"""
import os
import sys


def build_tables(n):
    """Per-size constants: full mask, popcounts, inequality bound tables, peers, units."""
    full = (1 << n) - 1
    pop = [bin(m).count("1") for m in range(full + 1)]
    # below[m]: values strictly smaller than the largest value of m
    below = [0] + [(1 << (m.bit_length() - 1)) - 1 for m in range(1, full + 1)]
    # above[m]: values strictly larger than the smallest value of m
    above = [full & ~((m & -m) * 2 - 1) for m in range(full + 1)]
    nn = n * n
    rows = [list(range(r * n, r * n + n)) for r in range(n)]
    cols = [list(range(c, nn, n)) for c in range(n)]
    peers = []
    for i in range(nn):
        r, c = divmod(i, n)
        peers.append(tuple(j for j in rows[r] + cols[c] if j != i))
    units = tuple(tuple(u) for u in rows + cols)
    return full, pop, below, above, peers, units


TABLES = {}


def solve(n, cells, ineqs):
    """Return the solved grid (list of value bitmasks) of one puzzle, or None."""
    t = TABLES.get(n)
    if t is None:
        t = TABLES[n] = build_tables(n)
    full, pop, below, above, peers, units = t
    nn = n * n
    smaller = [() for _ in range(nn)]  # cells that must hold a smaller value
    larger = [() for _ in range(nn)]   # cells that must hold a larger value
    for a, b in ineqs:
        larger[a] += (b,)
        smaller[b] += (a,)

    def propagate(dom, stack):
        pop_ = stack.pop
        push = stack.append
        while stack:
            c = pop_()
            m = dom[c]
            if not m & (m - 1):
                nm = ~m
                for p in peers[c]:
                    d = dom[p]
                    if d & m:
                        d &= nm
                        if not d:
                            return False
                        dom[p] = d
                        push(p)
            s = smaller[c]
            if s:
                lim = below[m]
                for p in s:
                    d = dom[p]
                    nd = d & lim
                    if nd != d:
                        if not nd:
                            return False
                        dom[p] = nd
                        push(p)
            s = larger[c]
            if s:
                lim = above[m]
                for p in s:
                    d = dom[p]
                    nd = d & lim
                    if nd != d:
                        if not nd:
                            return False
                        dom[p] = nd
                        push(p)
        return True

    def settle(dom, stack):
        """Propagate, then apply hidden singles per row/column, to a fixed point."""
        while True:
            if not propagate(dom, stack):
                return False
            for u in units:
                once = twice = 0
                for c in u:
                    m = dom[c]
                    twice |= once & m
                    once |= m
                if once != full:
                    return False
                uniq = once & ~twice
                if uniq:
                    for c in u:
                        m = dom[c]
                        x = m & uniq
                        if x and x != m:
                            if x & (x - 1):
                                return False
                            dom[c] = x
                            stack.append(c)
            if not stack:
                return True

    def search(dom):
        best = -1
        bc = 99
        for c in range(nn):
            k = pop[dom[c]]
            if 1 < k < bc:
                bc = k
                best = c
                if k == 2:
                    break
        if best < 0:
            return dom
        m = dom[best]
        while m:
            b = m & -m
            m ^= b
            d2 = dom[:]
            d2[best] = b
            if settle(d2, [best]):
                r = search(d2)
                if r is not None:
                    return r
        return None

    dom = [full] * nn
    stack = []
    for i, v in enumerate(cells):
        if v:
            dom[i] = 1 << (v - 1)
            stack.append(i)
    for a, b in ineqs:
        stack.append(a)
        stack.append(b)
    if not settle(dom, stack):
        return None
    return search(dom)


def solve_text(data):
    tok = data.split()
    pos = 1
    out = []
    for _ in range(int(tok[0])):
        n = int(tok[pos])
        k = int(tok[pos + 1])
        pos += 2
        nn = n * n
        cells = [int(x) for x in tok[pos:pos + nn]]
        pos += nn
        ineqs = []
        for _ in range(k):
            r1, c1, r2, c2 = tok[pos:pos + 4]
            pos += 4
            ineqs.append((int(r1) * n + int(c1), int(r2) * n + int(c2)))
        sol = solve(n, cells, ineqs)
        vals = [str(m.bit_length()) for m in sol]
        for r in range(0, nn, n):
            out.append(" ".join(vals[r:r + n]))
    out.append("")
    return "\n".join(out)


def main():
    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            sys.stdout.write(solve_text(f.read()))
        return
    ind = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    outd = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = [x for x in os.listdir(ind) if x.endswith(".in")] if os.path.isdir(ind) else []
    if not names:
        sys.stdout.write(solve_text(sys.stdin.read()))
        return
    for name in names:
        with open(os.path.join(ind, name)) as f:
            text = solve_text(f.read())
        with open(os.path.join(outd, name[:-3] + ".out"), "w") as f:
            f.write(text)


main()
