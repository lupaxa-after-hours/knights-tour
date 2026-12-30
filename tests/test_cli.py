"""Command-line interface."""

from __future__ import annotations

from itertools import islice

import pytest

from lupaxa.knights_tour import cli, get_version, render, solve
from lupaxa.knights_tour.cli import main


def _summary(output: str) -> list[str]:
    lines = output.splitlines()
    assert lines[-1].startswith("Time: ")
    assert lines[-1].endswith("s")
    return lines[-4:-1]


def test_default_draws_one_tour_on_a_chessboard(capsys: pytest.CaptureFixture[str]) -> None:
    """With no arguments the command draws one tour on an 8 by 8 board."""
    assert main([]) == 0
    output = capsys.readouterr().out
    assert render(next(solve(8))) in output
    assert "Solution 2 (" not in output
    assert _summary(output)[0] == "Solutions shown: 1"


def test_count_reports_totals_only(capsys: pytest.CaptureFixture[str]) -> None:
    """--count prints the totals and draws nothing."""
    assert main(["5", "--count"]) == 0
    output = capsys.readouterr().out
    assert len(output.splitlines()) == 4
    assert _summary(output) == ["Solutions: 1728", "Open: 1728", "Closed: 0"]


@pytest.mark.parametrize("size", ["4", "20x2"])
def test_size_without_solutions(size: str, capsys: pytest.CaptureFixture[str]) -> None:
    """A board with no tours is a normal result, whatever its size."""
    assert main([size, "--count"]) == 0
    assert _summary(capsys.readouterr().out) == ["Solutions: 0", "Open: 0", "Closed: 0"]
    assert main([size]) == 0
    assert _summary(capsys.readouterr().out) == ["Solutions shown: 0", "Open: 0", "Closed: 0"]


def test_show_draws_every_tour(capsys: pytest.CaptureFixture[str]) -> None:
    """--show draws and numbers each board."""
    assert main(["4x3", "--show"]) == 0
    output = capsys.readouterr().out
    assert f"Solution 1 (open)\n{render(next(solve(4, 3)))}\n" in output
    assert "Solution 16 (open)\n" in output
    assert _summary(output) == ["Solutions: 16", "Open: 16", "Closed: 0"]


def test_show_labels_closed_tours(capsys: pytest.CaptureFixture[str]) -> None:
    """Closed tours are labelled and counted."""
    assert main(["10X3", "--limit", "100"]) == 0
    output = capsys.readouterr().out
    closed = sum(tour.closed for tour in islice(solve(10, 3), 100))
    assert closed > 0
    assert output.count("(closed)") == closed
    assert _summary(output) == ["Solutions shown: 100", f"Open: {100 - closed}", f"Closed: {closed}"]


@pytest.mark.parametrize("flags", [["--limit", "3"], ["--show", "--limit", "3"]])
def test_limit_stops_early(flags: list[str], capsys: pytest.CaptureFixture[str]) -> None:
    """--limit works on boards too large to search fully."""
    assert main(["8", *flags]) == 0
    output = capsys.readouterr().out
    assert "Solution 3 (" in output
    assert "Solution 4 (" not in output
    assert _summary(output)[0] == "Solutions shown: 3"


def test_limit_above_total(capsys: pytest.CaptureFixture[str]) -> None:
    """A limit larger than the total shows everything."""
    assert main(["3x4", "--limit", "50"]) == 0
    assert _summary(capsys.readouterr().out)[0] == "Solutions shown: 16"


@pytest.mark.parametrize("argv", [["--count"], ["8", "--show"]])
def test_full_search_on_large_board_exits_one(argv: list[str], capsys: pytest.CaptureFixture[str]) -> None:
    """A full search of a large board is refused with a pointer to --limit."""
    assert main(argv) == 1
    assert "--limit" in capsys.readouterr().err


@pytest.mark.parametrize("argv", [["0"], ["-2"], ["five"], ["5x"], ["5x0"], ["5x5x5"], ["--limit", "0"], ["--limit", "x"], ["--count", "--show"], ["--count", "--limit", "2"]])
def test_bad_arguments_exit_two(argv: list[str]) -> None:
    """Invalid sizes and limits are usage errors."""
    with pytest.raises(SystemExit) as caught:
        main(argv)
    assert caught.value.code == 2


def test_version(capsys: pytest.CaptureFixture[str]) -> None:
    """--version prints the package version."""
    with pytest.raises(SystemExit) as caught:
        main(["--version"])
    assert caught.value.code == 0
    assert capsys.readouterr().out == f"knights-tour {get_version()}\n"


def test_interrupt_exits_130(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """Ctrl-C ends the search cleanly."""

    def interrupt(width: int, height: int) -> None:
        raise KeyboardInterrupt

    monkeypatch.setattr(cli, "count_solutions", interrupt)
    assert main(["5", "--count"]) == 130
    assert "knights-tour: error: interrupted" in capsys.readouterr().err
