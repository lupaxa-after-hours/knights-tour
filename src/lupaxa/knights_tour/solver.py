"""Backtracking solver for the knight's tour puzzle.

A tour visits every square once. Tours are counted as directed paths, so
the same route walked backwards, or a cycle begun on another square, is a
separate tour. A tour is closed when the last square is a knight's move
from the first. Every other tour is open.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

from lupaxa.knights_tour.exceptions import InvalidSizeError

Square = tuple[int, int]
"""A zero-based ``(row, column)`` position."""

_MOVES = ((1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2))


@dataclass(frozen=True)
class Tour:
    """One path through every square of a board."""

    width: int
    height: int
    path: tuple[Square, ...]

    @property
    def closed(self) -> bool:
        """Whether the knight can jump from the last square back to the first."""
        (row_a, col_a), (row_b, col_b) = self.path[0], self.path[-1]
        return (abs(row_a - row_b), abs(col_a - col_b)) in _MOVES


@dataclass(frozen=True)
class TourCount:
    """How many tours a board has, split into open and closed."""

    open: int
    closed: int

    @property
    def total(self) -> int:
        """The number of tours of both kinds."""
        return self.open + self.closed


def count_solutions(width: int, height: int | None = None) -> TourCount:
    """Count every tour on a ``width`` by ``height`` board.

    ``height`` defaults to ``width``. The search is exhaustive, so boards
    with more than about 30 squares can take a very long time.

    Raises
    ------
    InvalidSizeError
        If a dimension is not a positive integer.
    """
    width, height = _dimensions(width, height)
    graph = _graph(width, height)
    total = closed = 0
    for start, copies in _symmetric_starts(width, height, _starts(width, height, graph)).items():
        found, cycles = _count_from(graph, start)
        total += found * copies
        closed += cycles * copies
    return TourCount(open=total - closed, closed=closed)


def solve(width: int, height: int | None = None) -> Iterator[Tour]:
    """Return an iterator over every tour on a ``width`` by ``height`` board.

    ``height`` defaults to ``width``. Tours are found as they are requested
    and always arrive in the same order. Moves with the fewest onward moves
    are tried first, so the first tour is usually found quickly.

    Raises
    ------
    InvalidSizeError
        If a dimension is not a positive integer.
    """
    width, height = _dimensions(width, height)
    return _search(width, height)


def has_possible_tour(width: int, height: int | None = None) -> bool:
    """Return ``False`` when the board shape rules out every tour.

    ``True`` means only that the quick checks did not rule a tour out.
    """
    width, height = _dimensions(width, height)
    return bool(_starts(width, height, _graph(width, height)))


def _dimensions(width: int, height: int | None) -> tuple[int, int]:
    rows = width if height is None else height
    for name, value in (("width", width), ("height", rows)):
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise InvalidSizeError(f"board {name} must be a positive integer, got {value!r}")
    return width, rows


def _graph(width: int, height: int) -> list[list[int]]:
    graph = []
    for row in range(height):
        for col in range(width):
            graph.append([(row + dr) * width + col + dc for dr, dc in _MOVES if 0 <= row + dr < height and 0 <= col + dc < width])
    return graph


def _starts(width: int, height: int, graph: list[list[int]]) -> list[int]:
    """Return the squares a tour could start on, or none if no tour can exist."""
    size = len(graph)
    if size == 1:
        return [0]
    short, long = sorted((width, height))
    if short <= 2 or (short == 3 and long in (3, 5, 6)) or (short, long) == (4, 4):
        return []
    leaves = [square for square in range(size) if len(graph[square]) == 1]
    if len(leaves) > 2:
        return []
    starts = leaves or list(range(size))
    if size % 2:
        # The knight changes colour on every move, so a tour on an odd board starts on the majority colour.
        starts = [square for square in starts if square % 2 == 0]
    return starts


def _symmetric_starts(width: int, height: int, starts: list[int]) -> dict[int, int]:
    """Group starting squares that mirror each other and count each group."""
    groups: dict[int, int] = {}
    for square in starts:
        row, col = divmod(square, width)
        images = [(r, c) for r in (row, height - 1 - row) for c in (col, width - 1 - col)]
        if width == height:
            images += [(c, r) for r, c in images]
        first = min(r * width + c for r, c in images)
        groups[first] = groups.get(first, 0) + 1
    return groups


class _Board:
    """Search state. ``free`` holds the number of unvisited neighbours of each square."""

    def __init__(self, graph: list[list[int]]) -> None:
        self.graph = graph
        self.free = [len(moves) for moves in graph]
        self.seen = [False] * len(graph)
        self.stuck = self.free.count(0)  # Unvisited squares with no unvisited neighbour.

    def visit(self, square: int) -> None:
        free, seen = self.free, self.seen
        seen[square] = True
        if free[square] == 0:
            self.stuck -= 1
        for other in self.graph[square]:
            free[other] -= 1
            if free[other] == 0 and not seen[other]:
                self.stuck += 1

    def leave(self, square: int) -> None:
        free, seen = self.free, self.seen
        for other in self.graph[square]:
            if free[other] == 0 and not seen[other]:
                self.stuck -= 1
            free[other] += 1
        if free[square] == 0:
            self.stuck += 1
        seen[square] = False

    def alive(self, square: int) -> bool:
        """Whether the remaining squares can still follow ``square``."""
        if self.stuck == 0:
            return True
        if self.stuck > 1:
            return False
        return any(self.free[other] == 0 and not self.seen[other] for other in self.graph[square])

    def connected(self, square: int, remaining: int) -> bool:
        """Whether the unvisited squares still form one region reachable from ``square``."""
        if self.free[square] < 2:
            return True
        reached = {next(other for other in self.graph[square] if not self.seen[other])}
        pending = list(reached)
        while pending:
            for other in self.graph[pending.pop()]:
                if not self.seen[other] and other not in reached:
                    reached.add(other)
                    pending.append(other)
        return len(reached) == remaining


def _count_from(graph: list[list[int]], start: int) -> tuple[int, int]:
    size = len(graph)
    if size == 1:
        return 1, 0
    board = _Board(graph)
    closing = set(graph[start])
    seen = board.seen
    total = closed = 0

    def walk(square: int, length: int) -> None:
        nonlocal total, closed
        if length == size:
            total += 1
            if square in closing:
                closed += 1
            return
        for other in graph[square]:
            if not seen[other]:
                board.visit(other)
                if board.alive(other):
                    walk(other, length + 1)
                board.leave(other)

    board.visit(start)
    if board.alive(start):
        walk(start, 1)
    return total, closed


def _search(width: int, height: int) -> Iterator[Tour]:
    graph = _graph(width, height)
    size = len(graph)
    board = _Board(graph)
    free, seen = board.free, board.seen

    def onward(square: int) -> Iterator[int]:
        options = [other for other in graph[square] if not seen[other]]
        options.sort(key=lambda other: (free[other], -len(graph[other])))
        return iter(options)

    for start in _starts(width, height, graph):
        board.visit(start)
        if not board.alive(start):
            board.leave(start)
            continue
        path = [start]
        stack = [onward(start)]
        while stack:
            if len(path) == size:
                yield Tour(width, height, tuple(divmod(square, width) for square in path))
            step = _advance(board, stack[-1], size - len(path) - 1)
            if step is None:
                stack.pop()
                board.leave(path.pop())
            else:
                path.append(step)
                stack.append(onward(step))


def _advance(board: _Board, options: Iterator[int], remaining: int) -> int | None:
    """Visit the next promising square and return it."""
    for square in options:
        board.visit(square)
        if board.alive(square) and board.connected(square, remaining):
            return square
        board.leave(square)
    return None
