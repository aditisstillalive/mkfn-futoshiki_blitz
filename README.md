# Futoshiki Blitz solver

[![bounty](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/aditisstillalive/mkfn-futoshiki_blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/aditisstillalive/mkfn-futoshiki_blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

This is an entry for the make.fun speed bounty *Futoshiki Blitz: Fastest Inequality Grid Solver*. It solves batches
of Futoshiki puzzles (N×N, N = 4..8, Latin square plus `<` constraints between neighbouring cells) in pure
Python 3.13, standard library only.

## Run

```
MAKEFUN_INPUT_DIR=dir_with_one.in MAKEFUN_OUTPUT_DIR=outdir python3.13 -P -s main.py
python3.13 main.py puzzle.in          # prints the grids
```

## How it works (`main.py`)

- **Domains as bitmasks**: each cell holds an int, with bit `v-1` set when `v` is still possible.
- **Queue-driven propagation**: only the cells whose domain shrank are revisited. A decided cell leaves its
  row and column. Each inequality `a < b` cuts `a` below `max(b)` and `b` above `min(a)`, using
  precomputed `below`/`above` tables, so bounds carry through chains of empty cells.
- **Hidden singles and pigeonhole check** per row and column, using a once/twice bitmask sweep.
- **MRV branching**: branch on the cell with the fewest candidates, copying the domain list (one C-level slice)
  per branch. Puzzles have unique solutions, so the search stops at the first solution.

## Tools

- `tools/gen.py`: a seeded generator following the bounty's recipe (random Latin square, inequalities and
  givens read off it, made unique, then minimised), with its own independent solution counter.
- `tools/mkbench.sh`: builds a local suite shaped like the 10 hidden test kinds.
- `tools/check.py`: validates an output against its input.
- `tools/bench.py`: CPU time as the grader runs it (`python3.13 -P -s`), net of a do-nothing program.

License: MIT.
