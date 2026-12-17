"""Futoshiki Blitz solver: bitmask domains, queue-driven propagation, MRV search.

Reads the batch from $MAKEFUN_INPUT_DIR (default /input)/<id>.in and writes the
solved grids to $MAKEFUN_OUTPUT_DIR (default /output)/<id>.out.
Run by hand as `python3 main.py file.in` (or with stdin) to print the grids.
"""
import os
import sys
from operator import add


def place_unique(d, cells, u, push):
    """Hidden singles: each value of u is held by exactly one cell of the unit; fix those cells."""
    for c in cells:
        m = d[c]
        y = m & u
        if y and y != m:
            if y & (y - 1):
                return False
            d[c] = y
            push(c)
    return True


def make_sweep(units, nn, full):
    """Row/column sweep: pigeonhole check (every value must still fit somewhere in the unit) and
    hidden singles (values held by exactly one cell). Values already placed in unit k are kept in
    the done slot d[nn + k] (bit n set, so the slot never reads as a cell mask) and skipped."""
    work = tuple((nn + k, u[0], u[1], u[2:]) for k, u in enumerate(units))

    def sweep(d, push):
        for slot, c0, c1, rest in work:
            x = d[c0]
            y = d[c1]
            t = x & y
            o = x | y
            for c in rest:
                x = d[c]
                t |= o & x
                o |= x
            if o != full:
                return False
            u = o & ~(t | d[slot])
            if u:
                if not place_unique(d, units[slot - nn], u, push):
                    return False
                d[slot] |= u
        return True

    return sweep


def build_tables(n):
    """Per-size constants: full mask, MRV key, inequality bound tables, peers, units, sweep."""
    full = (1 << n) - 1
    # key[m]: 16 x candidate count of an open cell (a cell's inequality degree is taken off it to
    # break ties); DONE for a decided cell or a unit's done slot (bit n set)
    key = [bin(m).count("1") * 16 for m in range(full + 1)] + [DONE] * (full + 1)
    for b in range(n):
        key[1 << b] = DONE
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
    sweep = make_sweep(units, nn, full)
    rowof = [i // n for i in range(nn)]
    colof = [i % n for i in range(nn)]
    return full, key, below, above, peers, sweep, rowof, colof


DONE = 1600
BIT = [0] + [1 << i for i in range(8)]  # given value -> bitmask (0 = empty)
TABLES = {}


def solve(n, cells, ineqs):
    """Return the solved grid (list of value bitmasks) of one puzzle, or None."""
    t = TABLES.get(n)
    if t is None:
        t = TABLES[n] = build_tables(n)
    full, key, below, above, peers, sweep, rowof, colof = t
    nn = n * n
    smaller = [() for _ in range(nn)]  # cells that must hold a smaller value
    larger = [() for _ in range(nn)]   # cells that must hold a larger value
    linked = [False] * nn  # cells on an inequality: a shrink can move their bounds
    for a, b in ineqs:
        larger[a] += (b,)
        smaller[b] += (a,)
        linked[a] = linked[b] = True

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
                        # only a new single or a cell with inequalities has work to pass on
                        if linked[p] or not d & (d - 1):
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
        push = stack.append
        while True:
            if not propagate(dom, stack):
                return False
            if not sweep(dom, push):
                return False
            if not stack:
                return True

    kget = key.__getitem__
    # MRV tie-break: among cells with equally few candidates, the one on most inequalities
    bias = [-len(smaller[i]) - len(larger[i]) for i in range(nn)] + [0] * (2 * n)

    def search(dom):
        ks = list(map(add, map(kget, dom), bias))
        k = min(ks)
        if k >= DONE - 8:
            return dom
        best = ks.index(k)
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

    # initial domains in bulk: an empty cell starts without its row's and column's givens
    bits = list(map(BIT.__getitem__, cells))
    ru = [sum(bits[i:i + n]) for i in range(0, nn, n)]
    cu = [sum(bits[i:nn:n]) for i in range(n)]
    dom = [b or full & ~(ru[r] | cu[c]) for b, r, c in zip(bits, rowof, colof)]
    # then the cells that still have work: new singles and every cell on an inequality
    stack = [i for i in range(nn) if linked[i] or not (bits[i] or dom[i] & (dom[i] - 1))]
    dom += [full + 1] * (2 * n)  # one done slot per row and column
    if not settle(dom, stack):
        return None
    return search(dom)


NAME = {1 << i: str(i + 1) for i in range(8)}  # decided mask -> its number as text


def solve_text(data):
    v = list(map(int, data.split()))
    pos = 1
    out = []
    for _ in range(v[0]):
        n = v[pos]
        k = v[pos + 1]
        pos += 2
        nn = n * n
        cells = v[pos:pos + nn]
        pos += nn
        q = v[pos:pos + 4 * k]
        pos += 4 * k
        ineqs = list(zip([r * n + c for r, c in zip(q[0::4], q[1::4])],
                         [r * n + c for r, c in zip(q[2::4], q[3::4])]))
        vals = list(map(NAME.__getitem__, solve(n, cells, ineqs)[:nn]))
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


if __name__ == "__main__":
    main()
