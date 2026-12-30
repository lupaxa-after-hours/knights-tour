"""Command-line interface for lupaxa.knights_tour."""

from __future__ import annotations

import argparse
import os
import re
import sys
from collections.abc import Sequence
from itertools import islice
from time import perf_counter

from lupaxa.knights_tour.exceptions import KnightsTourError
from lupaxa.knights_tour.render import render
from lupaxa.knights_tour.solver import TourCount, count_solutions, has_possible_tour, solve
from lupaxa.knights_tour.version import get_version

DEFAULT_SIZE = 8
MAX_COUNTED_SQUARES = 30


def build_parser() -> argparse.ArgumentParser:
    """Return the knights-tour argument parser."""
    parser = argparse.ArgumentParser(prog="knights-tour", description="Find knight's tours that visit every square of a board once. By default one tour is drawn.")
    parser.add_argument("size", nargs="?", type=_board_size, default=(DEFAULT_SIZE, DEFAULT_SIZE), help=f"Board size as N or WIDTHxHEIGHT. The default is {DEFAULT_SIZE}.")
    parser.add_argument("--show", action="store_true", help=f"Draw every solution. Boards of up to {MAX_COUNTED_SQUARES} squares.")
    parser.add_argument("--limit", type=_positive_int, metavar="N", help="Draw at most N solutions and stop searching.")
    parser.add_argument("--count", action="store_true", help=f"Count every solution without drawing. Boards of up to {MAX_COUNTED_SQUARES} squares.")
    parser.add_argument("--version", action="version", version=f"knights-tour {get_version()}")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return a process exit code."""
    try:
        return _run(argv)
    except KeyboardInterrupt:
        print("knights-tour: error: interrupted", file=sys.stderr)
        return 130
    except BrokenPipeError:
        return _silence_broken_pipe()
    except KnightsTourError as exc:
        print(f"knights-tour: error: {exc}", file=sys.stderr)
        return 1


def _run(argv: Sequence[str] | None) -> int:
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    if args.count and (args.show or args.limit is not None):
        parser.error("--count cannot be combined with --show or --limit")
    width, height = args.size
    limit = args.limit if args.count or args.show or args.limit is not None else 1
    if limit is None and width * height > MAX_COUNTED_SQUARES and has_possible_tour(width, height):
        raise KnightsTourError(f"board {width}x{height} is too large to search fully (the maximum is {MAX_COUNTED_SQUARES} squares); use --limit N")
    start = perf_counter()
    found = count_solutions(width, height) if args.count else _show(width, height, limit)
    elapsed = perf_counter() - start
    label = "Solutions" if limit is None else "Solutions shown"
    print(f"{label}: {found.total}")
    print(f"Open: {found.open}")
    print(f"Closed: {found.closed}")
    print(f"Time: {elapsed:.3f}s")
    sys.stdout.flush()
    return 0


def _show(width: int, height: int, limit: int | None) -> TourCount:
    shown = closed = 0
    for tour in islice(solve(width, height), limit):
        shown += 1
        closed += tour.closed
        kind = "closed" if tour.closed else "open"
        print(f"Solution {shown} ({kind})")
        print(render(tour))
        print()
    return TourCount(open=shown - closed, closed=closed)


def _board_size(value: str) -> tuple[int, int]:
    match = re.fullmatch(r"([0-9]+)(?:[xX]([0-9]+))?", value)
    if match is None:
        raise argparse.ArgumentTypeError(f"{value!r} is not a size such as 5 or 6x4")
    width = _positive_int(match[1])
    height = width if match[2] is None else _positive_int(match[2])
    return width, height


def _positive_int(value: str) -> int:
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"{value!r} is not an integer") from exc
    if number < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def _silence_broken_pipe() -> int:
    """Point stdout at ``/dev/null`` so process shutdown does not raise again."""
    try:
        fd = sys.stdout.fileno()
    except (AttributeError, OSError, ValueError):
        return 0
    try:
        devnull = os.open(os.devnull, os.O_WRONLY)
    except OSError:
        return 0
    try:
        os.dup2(devnull, fd)
    except OSError:
        return 0
    finally:
        os.close(devnull)
    return 0
