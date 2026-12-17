# Futoshiki Blitz: Fastest Inequality Grid Solver

[![make.fun](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/ASEP9929/makefun-futoshiki-blitz-01/rank.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/ASEP9929/makefun-futoshiki-blitz-01/reward.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Entry for the make.fun bounty [Futoshiki Blitz: Fastest Inequality Grid Solver](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989).

## Approach

`main.py` (Python 3.13, standard library only) solves each Futoshiki puzzle
with bitmask domains per cell and queue-driven constraint propagation:

- a cell reduced to one value removes that value from its row and column;
- each inequality `a < b` trims `a` below the largest value left for `b`
  and `b` above the smallest value left for `a`, chaining through empty
  cells via the work queue;
- hidden singles are placed in any row or column whose domains changed
  since the last sweep (dirty-unit tracking).

Search branches on the cell with the fewest remaining values (MRV),
trying values least-constraining first, copying the mask list per branch.

## I/O

In grading the program reads the single `/input/<id>.in` file (or
`$MAKEFUN_INPUT_DIR`) and writes `/output/<id>.out` (or
`$MAKEFUN_OUTPUT_DIR`). Run by hand with no input directory present, it
reads the batch from standard input and writes the solved grids to
standard output, so the brief's sample check works locally:

```sh
python3 main.py < sample.txt
```
