"""A/B timing of two solver files in one process, alternating per file, min over reps.

usage: python3.13 tools/ab.py A.py B.py [--reps R] file.in ...
Alternating tightly keeps machine-load swings from favouring either side.
"""
import importlib.util
import sys
import time


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    args = sys.argv[1:]
    reps = 15
    if "--reps" in args:
        i = args.index("--reps")
        reps = int(args[i + 1])
        del args[i:i + 2]
    a, b = load(args[0], "a"), load(args[1], "b")
    ta = tb = 0.0
    for f in args[2:]:
        text = open(f).read()
        ra = a.solve_text(text)
        assert ra.split() == b.solve_text(text).split(), "outputs differ on " + f
        best = [1e9, 1e9]
        for _ in range(reps):
            for j, m in enumerate((a, b)):
                m.TABLES.clear()
                t0 = time.process_time()
                m.solve_text(text)
                best[j] = min(best[j], time.process_time() - t0)
        ta += best[0]
        tb += best[1]
        print("%-28s A %7.2f ms  B %7.2f ms  B/A %.3f" % (f.split("/")[-1], best[0] * 1e3, best[1] * 1e3, best[1] / best[0]))
    print("TOTAL A %.1f ms  B %.1f ms  B/A %.3f" % (ta * 1e3, tb * 1e3, tb / ta))


main()
