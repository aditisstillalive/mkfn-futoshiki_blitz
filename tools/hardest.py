"""Pick the puzzles that take main.py the longest to solve, to build a worst-case stress file.

usage: python3.13 tools/hardest.py K file.in [file.in ...] > stress.in
"""
import importlib.util
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    spec = importlib.util.spec_from_file_location("entry", os.path.join(ROOT, "main.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    k = int(sys.argv[1])
    scored = []
    for f in sys.argv[2:]:
        tok = open(f).read().split()
        pos = 1
        for _ in range(int(tok[0])):
            n, q = int(tok[pos]), int(tok[pos + 1])
            ln = 2 + n * n + 4 * q
            body = tok[pos:pos + ln]
            pos += ln
            t0 = time.process_time()
            mod.solve_text("1 " + " ".join(body))
            scored.append((time.process_time() - t0, n, q, body))
    scored.sort(key=lambda s: -s[0])
    out = [str(min(k, len(scored)))]
    for t, n, q, body in scored[:k]:
        sys.stderr.write("%.2f ms n=%d k=%d\n" % (t * 1e3, n, q))
        out.append("%s %s" % (body[0], body[1]))
        cells = body[2:2 + n * n]
        for r in range(n):
            out.append(" ".join(cells[r * n:(r + 1) * n]))
        rest = body[2 + n * n:]
        for i in range(0, len(rest), 4):
            out.append(" ".join(rest[i:i + 4]))
    sys.stdout.write("\n".join(out) + "\n")


main()
