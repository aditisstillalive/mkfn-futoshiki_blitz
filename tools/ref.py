"""A model of the house reference as RULES describes it, for calibrating local test hardness.

Bitmask cells; a single leaves its row and column; each inequality trims the smaller cell below
the larger's max and the larger above the smaller's min; sweep every cell until nothing changes;
branch on the first cell with fewest values, smallest value first, copying the masks.
"""


def solve_one(n, cells, ineqs):
    nn = n * n
    full = (1 << n) - 1

    def sweep(d):
        ch = True
        while ch:
            ch = False
            for i in range(nn):
                m = d[i]
                if not m:
                    return False
                if not m & (m - 1):
                    r, c = divmod(i, n)
                    for j in list(range(r * n, r * n + n)) + list(range(c, nn, n)):
                        if j != i and d[j] & m:
                            d[j] &= ~m
                            ch = True
            for a, b in ineqs:
                hi = d[b].bit_length()
                na = d[a] & ((1 << (hi - 1)) - 1) if hi else 0
                lo = (d[a] & -d[a]).bit_length()
                nb = d[b] & ~((1 << lo) - 1) if lo else 0
                if na != d[a] or nb != d[b]:
                    d[a], d[b] = na, nb
                    ch = True
                    if not na or not nb:
                        return False
        return True

    def rec(d):
        if not sweep(d):
            return None
        best, bc = -1, 99
        for i in range(nn):
            k = bin(d[i]).count("1")
            if 1 < k < bc:
                best, bc = i, k
        if best < 0:
            return d
        m = d[best]
        while m:
            b = m & -m
            m ^= b
            e = d[:]
            e[best] = b
            r = rec(e)
            if r:
                return r
        return None

    d = [1 << (v - 1) if v else full for v in cells]
    return rec(d)


def solve_text(data):
    tok = data.split()
    pos = 1
    out = []
    for _ in range(int(tok[0])):
        n, k = int(tok[pos]), int(tok[pos + 1])
        pos += 2
        cells = [int(x) for x in tok[pos:pos + n * n]]
        pos += n * n
        q = []
        for _ in range(k):
            r1, c1, r2, c2 = (int(x) for x in tok[pos:pos + 4])
            pos += 4
            q.append((r1 * n + c1, r2 * n + c2))
        s = solve_one(n, cells, q)
        out += [" ".join(str(m.bit_length()) for m in s[r * n:r * n + n]) for r in range(n)]
    return "\n".join(out) + "\n"
