"""Board rendering."""

from __future__ import annotations

from lupaxa.knights_tour import Tour, render, solve


def test_render_numbers_the_squares() -> None:
    """Each square shows its position in the tour, starting at 1."""
    path = tuple((row, col) for row in range(3) for col in range(4))
    expected = "\n".join(
        [
            "+----+----+----+----+",
            "|  1 |  2 |  3 |  4 |",
            "+----+----+----+----+",
            "|  5 |  6 |  7 |  8 |",
            "+----+----+----+----+",
            "|  9 | 10 | 11 | 12 |",
            "+----+----+----+----+",
        ]
    )
    assert render(Tour(4, 3, path)) == expected


def test_render_single_square() -> None:
    """Cells are as wide as the largest number."""
    assert render(next(solve(1))) == "+---+\n| 1 |\n+---+"
