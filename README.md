# Futoshiki Blitz: Fastest Inequality Grid Solver

[![make.fun](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/achields/futoshiki-blitz-20261219/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/achields/futoshiki-blitz-20261219/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Entry for the make.fun bounty
[Futoshiki Blitz: Fastest Inequality Grid Solver](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989).

## Problem

Read a batch of `T` (1..32) Futoshiki puzzles, each `N` (4..8) with `K`
inequality constraints `r1 c1 r2 c2` meaning `grid[r1][c1] < grid[r2][c2]`.
Every row and column must contain `1..N` once; each puzzle has a unique
solution. Output the solved grid for each puzzle.

## Algorithm

Constraint propagation over bitmask candidate sets, then MRV search:

- Each cell keeps its possible values as a bitmask. A work queue holds the
  cells whose mask just shrank.
- A cell reduced to one value removes that value from its row and column.
- Each inequality pushes bounds through empty cells: if `a < b`, then `b`
  loses every value `<= min(a)` and `a` loses every value `>= max(b)`, so
  chains of inequalities tighten transitively.
- Hidden singles (a value with only one candidate cell in a row or column)
  are forced before branching — minimal-clue puzzles need them.
- Branching picks the cell with the fewest candidates (MRV), values in
  ascending order, copying the mask list per guess.

## Usage

On the grader the program reads the only file in `/input/*.in` and writes
`/output/<id>.out`. Locally it falls back to stdin/stdout:

```sh
python3 main.py < sample.txt
```

Verified against the kit's three public examples (brief, edges, practice)
plus generated 8x8 batches with few givens.
