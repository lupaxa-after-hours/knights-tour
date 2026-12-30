"""Solve the knight's tour puzzle."""

from __future__ import annotations

from .exceptions import InvalidSizeError, KnightsTourError
from .render import render
from .solver import Square, Tour, TourCount, count_solutions, solve
from .version import __version__, get_version

__all__ = [
    "InvalidSizeError",
    "KnightsTourError",
    "Square",
    "Tour",
    "TourCount",
    "__version__",
    "count_solutions",
    "get_version",
    "render",
    "solve",
]
