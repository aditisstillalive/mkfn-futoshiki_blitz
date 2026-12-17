"""In-process timing of a solver's solve_text per file (and per puzzle for the slowest).

usage: python3.13 tools/prof.py [--main path] [--reps R] [--top K] file.in ...
"""
import importlib.util
import os
import sys
import time


def load(path):
    spec = importlib.util.spec_from_file_location("entry", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def split(text):
    tok = text.split()
    pos = 1
    out = []
    for _ in range(int(tok[0])):
        n, k = int(tok[pos]), int(tok[pos + 1])
        ln = 2 + n * n + 4 * k
        out.append("1 " + " ".join(tok[pos:pos + ln]))
        pos += ln
    return out


def main():
    args = sys.argv[1:]
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "main.py")
    reps, top = 3, 0
    while args and args[0].startswith("--"):
        if args[0] == "--main":
            path = args[1]
        elif args[0] == "--reps":
            reps = int(args[1])
        elif args[0] == "--top":
            top = int(args[1])
        args = args[2:]
    mod = load(path)
    total = 0.0
    slow = []
    for f in args:
        text = open(f).read()
        best = 1e9
        for _ in range(reps):
            if hasattr(mod, "TABLES"):
                mod.TABLES.clear()  # a real run builds its per-size tables once per file
            t0 = time.process_time()
            mod.solve_text(text)
            best = min(best, time.process_time() - t0)
        total += best
        print("%-34s %8.1f ms" % (os.path.basename(f), best * 1e3))
        if top:
            for i, p in enumerate(split(text)):
                t0 = time.process_time()
                mod.solve_text(p)
                slow.append((time.process_time() - t0, os.path.basename(f), i, p.split()[1]))
    print("TOTAL %.1f ms" % (total * 1e3))
    for t, f, i, n in sorted(slow, reverse=True)[:top]:
        print("  %7.2f ms  %s #%d n=%s" % (t * 1e3, f, i, n))


main()
