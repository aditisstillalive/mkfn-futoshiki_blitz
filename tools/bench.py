"""Time main.py as the grader runs it (python3.13 -P -s, file in, file out), net of a null program.

usage: python3 tools/bench.py [--reps R] [--main path/main.py] file.in [file.in ...]
Prints per file: median CPU ms (user+sys) of main, of the null program, the net, and max wall ms.
"""
import os
import resource
import shutil
import subprocess
import sys
import tempfile
import time

PY = shutil.which("python3.13") or sys.executable


def run(prog, infile):
    with tempfile.TemporaryDirectory() as ind, tempfile.TemporaryDirectory() as outd:
        shutil.copy(infile, os.path.join(ind, "t.in"))
        env = dict(os.environ, MAKEFUN_INPUT_DIR=ind, MAKEFUN_OUTPUT_DIR=outd)
        r0 = resource.getrusage(resource.RUSAGE_CHILDREN)
        w0 = time.perf_counter()
        subprocess.run([PY, "-P", "-s", prog], env=env, check=True, stdin=subprocess.DEVNULL)
        w = time.perf_counter() - w0
        r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
        cpu = (r1.ru_utime - r0.ru_utime) + (r1.ru_stime - r0.ru_stime)
        outp = os.path.join(outd, "t.out")
        out = open(outp).read() if os.path.exists(outp) else ""
        return cpu, w, out


def main():
    args = sys.argv[1:]
    reps = 5
    prog = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "main.py")
    while args and args[0].startswith("--"):
        if args[0] == "--reps":
            reps = int(args[1])
        elif args[0] == "--main":
            prog = os.path.abspath(args[1])
        args = args[2:]
    null = os.path.join(tempfile.gettempdir(), "mkfn_null.py")
    with open(null, "w") as f:
        f.write("pass\n")
    tot = 0.0
    for infile in args:
        cs, ws, ns = [], [], []
        for _ in range(reps):
            c, w, _ = run(prog, infile)
            cs.append(c)
            ws.append(w)
            ns.append(run(null, infile)[0])
        cs.sort()
        ns.sort()
        net = cs[reps // 2] - ns[reps // 2]
        tot += net
        print("%-40s cpu %7.1f ms  null %6.1f  net %7.1f  maxwall %7.1f" % (
            os.path.basename(infile), cs[reps // 2] * 1e3, ns[reps // 2] * 1e3, net * 1e3, max(ws) * 1e3))
    print("TOTAL net %.1f ms" % (tot * 1e3))


main()
