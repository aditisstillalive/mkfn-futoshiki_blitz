"""Check an output file against its input: every grid a Latin square keeping givens and inequalities.

usage: python3 tools/check.py file.in file.out
"""
import sys


def main():
    tok = open(sys.argv[1]).read().split()
    got = [int(x) for x in open(sys.argv[2]).read().split()]
    t = int(tok[0])
    pos = 1
    g = 0
    for p in range(t):
        n, k = int(tok[pos]), int(tok[pos + 1])
        pos += 2
        cells = [int(x) for x in tok[pos:pos + n * n]]
        pos += n * n
        grid = got[g:g + n * n]
        g += n * n
        assert len(grid) == n * n, "puzzle %d: short output" % p
        for r in range(n):
            assert sorted(grid[r * n:r * n + n]) == list(range(1, n + 1)), "puzzle %d row %d" % (p, r)
            assert sorted(grid[r::n]) == list(range(1, n + 1)), "puzzle %d col %d" % (p, r)
        for i, v in enumerate(cells):
            assert not v or grid[i] == v, "puzzle %d given %d" % (p, i)
        for _ in range(k):
            r1, c1, r2, c2 = (int(x) for x in tok[pos:pos + 4])
            pos += 4
            assert grid[r1 * n + c1] < grid[r2 * n + c2], "puzzle %d ineq" % p
    assert g == len(got), "extra numbers in output"
    print("ok", t, "puzzles")


main()
