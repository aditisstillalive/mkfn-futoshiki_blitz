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
  Only new singles and cells on an inequality are queued; other shrinks just mark their row and column.
- **Hidden singles and pigeonhole check** per row and column, using a once/twice bitmask sweep. Only rows and
  columns touched since the last sweep are visited, and values already placed in a unit are remembered in a
  per-unit "done" slot stored in the same list as the cells.
- **Bulk start**: each empty cell's initial domain comes from its row and column sums of the given bits in one
  pass, instead of propagating every given one at a time.
- **MRV branching** chooses at C speed (`map`/`min`/`index` over a key table) the cell with the fewest
  candidates, breaking ties by its number of inequalities. Each branch copies the domain list with one C-level
  slice, and the last value reuses the parent's list. Puzzles have unique solutions, so the search stops at
  the first solution.
- **Lean start-up**: imports only `os`, `sys` and the C `_operator` module, and builds per-size tables lazily.

## Testing and timing

- `sh tools/mkbench.sh` builds a 10-file suite shaped like the hidden tests, deliberately harder: its
  few-givens 8×8 file needs about 19× the practice file's work for a model of the house reference.
- Every output is checked by `tools/check.py`, and every generated puzzle's uniqueness is re-checked by an
  independent counter in `tools/gen.py`.
- `tools/ab.py` A/B-times two versions in one process, alternating, because the dev machine is noisy.

## Tools

- `tools/gen.py`: a seeded generator following the bounty's recipe (random Latin square, inequalities and
  givens read off it, made unique, then minimised), with its own independent solution counter.
- `tools/mkbench.sh`: builds a local suite shaped like the 10 hidden test kinds.
- `tools/check.py`: validates an output against its input.
- `tools/bench.py`: CPU time as the grader runs it (`python3.13 -P -s`), net of a do-nothing program.

License: MIT.
