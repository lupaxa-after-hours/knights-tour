"""Text rendering for knight's tours."""

from __future__ import annotations

from lupaxa.knights_tour.solver import Tour


def render(tour: Tour) -> str:
    """Return ``tour`` drawn as an ASCII grid, numbering the squares from 1.

    The result has no trailing newline.
    """
    grid = [[""] * tour.width for _ in range(tour.height)]
    digits = len(str(len(tour.path)))
    for number, (row, col) in enumerate(tour.path, start=1):
        grid[row][col] = str(number).rjust(digits)
    border = ("+" + "-" * (digits + 2)) * tour.width + "+"
    lines = [border]
    for cells in grid:
        lines.append("| " + " | ".join(cells) + " |")
        lines.append(border)
    return "\n".join(lines)
