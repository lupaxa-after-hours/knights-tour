"""Solver behaviour."""

from __future__ import annotations

from itertools import islice, pairwise

import pytest

from lupaxa.knights_tour import InvalidSizeError, Tour, TourCount, count_solutions, solve

MOVES = {(1, 2), (2, 1)}
KNOWN_COUNTS = [
    (1, 1, 1, 0),
    (2, 2, 0, 0),
    (3, 3, 0, 0),
    (4, 4, 0, 0),
    (1, 8, 0, 0),
    (2, 9, 0, 0),
    (5, 3, 0, 0),
    (6, 3, 0, 0),
    (4, 3, 16, 0),
    (3, 4, 16, 0),
    (7, 3, 104, 0),
    (5, 4, 164, 0),
    (5, 5, 1728, 0),
]


def _is_jump(a: tuple[int, int], b: tuple[int, int]) -> bool:
    return (abs(a[0] - b[0]), abs(a[1] - b[1])) in MOVES


def _assert_valid(tour: Tour) -> None:
    assert sorted(tour.path) == [(row, col) for row in range(tour.height) for col in range(tour.width)]
    assert all(_is_jump(a, b) for a, b in pairwise(tour.path))


def _brute_force(width: int, height: int) -> TourCount:
    """Count tours with no pruning and no symmetry."""
    squares = [(row, col) for row in range(height) for col in range(width)]
    moves = {a: [b for b in squares if _is_jump(a, b)] for a in squares}
    opened = closed = 0

    def walk(start: tuple[int, int], here: tuple[int, int], seen: set[tuple[int, int]]) -> None:
        nonlocal opened, closed
        if len(seen) == len(squares):
            if _is_jump(start, here):
                closed += 1
            else:
                opened += 1
            return
        for other in moves[here]:
            if other not in seen:
                seen.add(other)
                walk(start, other, seen)
                seen.remove(other)

    for start in squares:
        walk(start, start, {start})
    return TourCount(open=opened, closed=closed)


@pytest.mark.parametrize(("width", "height", "opened", "closed"), KNOWN_COUNTS)
def test_count_matches_known_totals(width: int, height: int, opened: int, closed: int) -> None:
    """Counting agrees with the published totals."""
    count = count_solutions(width, height)
    assert count == TourCount(open=opened, closed=closed)
    assert count.total == opened + closed


def test_count_includes_closed_tours() -> None:
    """A 10 by 3 board has both kinds of tour."""
    assert count_solutions(10, 3) == TourCount(open=5136, closed=960)


@pytest.mark.parametrize(("width", "height"), [(3, 4), (4, 5), (3, 7), (3, 8)])
def test_count_matches_brute_force(width: int, height: int) -> None:
    """Pruning and symmetry lose no tours."""
    assert count_solutions(width, height) == _brute_force(width, height)


@pytest.mark.parametrize(("width", "height", "opened", "closed"), KNOWN_COUNTS)
def test_tours_are_valid_and_distinct(width: int, height: int, opened: int, closed: int) -> None:
    """Every tour visits each square once using legal moves."""
    tours = list(solve(width, height))
    assert len(tours) == opened + closed
    assert len(set(tours)) == len(tours)
    for tour in tours:
        _assert_valid(tour)


@pytest.mark.parametrize(("width", "height"), [(6, 6), (8, 8), (9, 9), (12, 7)])
def test_first_tour_on_a_large_board(width: int, height: int) -> None:
    """Boards too large to enumerate still yield a tour."""
    _assert_valid(next(solve(width, height)))


def test_closed_flag() -> None:
    """The closed flag reflects the jump from the end back to the start."""
    tours = list(islice(solve(10, 3), 100))
    assert any(tour.closed for tour in tours)
    assert all(tour.closed == _is_jump(tour.path[0], tour.path[-1]) for tour in tours)


def test_height_defaults_to_width() -> None:
    """One dimension means a square board."""
    assert count_solutions(1) == count_solutions(1, 1)
    assert next(solve(6)) == next(solve(6, 6))


def test_interleaved_iterators_are_independent() -> None:
    """Two searches do not share state."""
    expected = list(solve(4, 3))
    first, second = solve(4, 3), solve(4, 3)
    assert [(next(first), next(second)) for _ in expected] == [(tour, tour) for tour in expected]


@pytest.mark.parametrize("size", [0, -1, True, 4.0, "8"])
def test_invalid_size_is_rejected(size) -> None:
    """Both entry points reject a bad dimension immediately."""
    for search in (count_solutions, solve):
        with pytest.raises(InvalidSizeError):
            search(size)
        with pytest.raises(InvalidSizeError):
            search(5, size)
