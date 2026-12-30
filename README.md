<p align="center">
  <a href="https://github.com/lupaxa-after-hours">
    <img src="https://raw.githubusercontent.com/the-lupaxa-project/brand-assets/master/logos/organisations/after-hours/readme-logo.png" alt="After Hours" />
  </a>
</p>

<h1 align="center">Knights Tour</h1>

Solve the knight's tour puzzle: move a knight around a chessboard so that
it visits every square exactly once. The same package is a Python library
and a command.

The import path is `lupaxa.knights_tour`. The console scripts are
`knights-tour` and `lupaxa-knights-tour`.

## Install

```bash
pip install lupaxa-knights-tour
```

Requires Python 3.11 or newer. The standard library is enough.

From a checkout of this repository:

```bash
pip install -e ".[dev]"
```

## Command Line

The command draws one tour on a standard 8 by 8 chessboard. Every run ends
with the number of tours, split into open and closed, and the time taken.

```bash
knights-tour
knights-tour 10x6
knights-tour 8 --limit 3
knights-tour 5 --count
knights-tour 4x3 --show
python -m lupaxa.knights_tour 6
```

`lupaxa-knights-tour` is the same command.

| Argument    | Meaning                                                |
| ----------- | ------------------------------------------------------ |
| `size`      | Board size as `N` or `WIDTHxHEIGHT`. The default is 8. |
| `--limit N` | Draw at most N solutions and stop searching            |
| `--show`    | Draw every solution                                    |
| `--count`   | Count every solution without drawing any               |
| `--version` | Print the version and exit                             |

By default and with `--limit`, the search stops early, so the summary
covers only the solutions shown. `--show` and `--count` search the whole
board and report the total. Press Ctrl-C to stop a long search.

> **Note:** `--show` and `--count` accept boards of up to 30 squares.
> Larger boards have far too many tours, as the table at the end of this
> page shows. A board whose shape rules out every tour, such as `20x2`,
> still reports zero.

## Library

```python
from lupaxa.knights_tour import count_solutions, render, solve

count = count_solutions(5)
print(count.total, count.open, count.closed)  # 1728 1728 0

tour = next(solve(8))
print(tour.closed)
print(render(tour))
```

-   `count_solutions(width, height)` returns a `TourCount` with `total`,
    `open`, and `closed`. It has no size limit, so keep boards small.
-   `solve(width, height)` returns an iterator of `Tour` objects. Tours are
    found as you ask for them, always in the same order. `tour.path` holds
    zero-based `(row, column)` pairs and `tour.closed` says whether the
    tour is closed.
-   `render(tour)` returns the board drawn as an ASCII grid, with the
    squares numbered in visiting order.

`height` is optional and defaults to `width`. A dimension that is not a
positive integer raises `InvalidSizeError`, which derives from
`KnightsTourError` and `ValueError`.

## How Tours Are Counted

Every starting square and both directions count separately. A tour is
closed when the knight can jump from the last square back to the first,
and each starting point on that cycle counts as its own tour. Every other
tour is open.

The solver uses backtracking. It abandons a path once a square is cut off,
and `solve` tries the moves with the fewest onward moves first, which is
known as Warnsdorff's rule. `count_solutions` searches one starting square
for each group of mirrored squares.

## How Many Tours There Are

| Board      | Tours                          | Time to find and draw them all |
| ---------- | ------------------------------ | ------------------------------ |
| 1x1        | 1                              | Instant                        |
| 2x2 to 4x4 | 0                              | Instant                        |
| 5x5        | 1,728                          | About 1 second                 |
| 6x6        | 6,637,920                      | About 10 minutes               |
| 7x7        | 165,575,218,320                | About 6 months                 |
| 8x8        | 19,591,828,170,979,904         | About 60,000 years             |
| 9x9        | 14,598,563,757,059,375,313,072 | About 50 billion years         |

These totals come from [OEIS A165134](https://oeis.org/A165134) and count
tours the same way this program does. The larger totals were worked out
with specialised counting algorithms that never visit each tour one by
one.

The times for 6x6 and above are rough estimates. They assume this program
finds and draws 10,000 tours a second, close to the rate measured on one
laptop. Printing to a real terminal would be slower.

<a href="https://github.com/the-lupaxa-project">
    <img src="https://raw.githubusercontent.com/the-lupaxa-project/brand-assets/master/logos/components/footer-for-child-orgs.svg" alt="The Lupaxa Project Footer" width="100%" />
</a>
