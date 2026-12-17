#!/bin/sh
# Build a local test suite shaped like the bounty's 10 hidden test kinds (see RULES "The hidden tests").
# usage: sh tools/mkbench.sh [outdir]   (default bench/)
set -e
D=${1:-bench}
G="python3.13 $(dirname "$0")/gen.py"
mkdir -p "$D"
$G 101 20 8   0.55 0.05        > "$D/h01-8x8-many-ineq.in" &
$G 102 30 5-8 0.30 0.15        > "$D/h02-mixed.in" &
$G 103 25 7-8 0.10 0.45 keep   > "$D/h03-more-givens.in" &
$G 104 30 8   0.30 0.10        > "$D/h04-8x8.in" &
wait
$G 105 30 7   0.30 0.12        > "$D/h05-7x7.in" &
$G 106 30 8   0.00 0.20        > "$D/h06-8x8-no-ineq.in" &
$G 107 25 6-8 0.35 0.30 keep   > "$D/h07-keep-clues.in" &
$G 108 30 4-8 0.30 0.15        > "$D/h08-4to8.in" &
wait
$G 109 30 5-8 0.20 0.15        > "$D/h09-5to8.in" &
$G 110 30 5-8 0.40 0.10        > "$D/h10-5to8.in" &
$G 111 60 8   0.25 0.08        > "$D/pool8.in" &
$G 112 60 8   0.40 0.04        > "$D/pool8b.in" &
wait
