"""Public exceptions for the knight's tour solver."""

from __future__ import annotations


class KnightsTourError(Exception):
    """Base application error."""


class InvalidSizeError(KnightsTourError, ValueError):
    """Board width or height is not a positive integer."""
