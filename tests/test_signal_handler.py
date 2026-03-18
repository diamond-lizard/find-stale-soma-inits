#!/usr/bin/env python3
"""Tests for signal handler with constructed partial results."""
from __future__ import annotations

import json
import os

import pytest

from find_stale_soma_inits.output import make_stale_result
from find_stale_soma_inits.progress import make_counters
from find_stale_soma_inits.signal_handler import (
    handle_early_interrupt,
    handle_interrupt,
)


def test_interrupt_writes_interrupted_true(tmp_path: object) -> None:
    """Handler writes JSON output with interrupted: true."""
    out = str(tmp_path) + "/output.json"  # type: ignore[operator]
    r1 = make_stale_result("init.el", "o", "r", "sha1")
    counters = make_counters()
    counters["stale"] = 1
    with pytest.raises(SystemExit, match="1"):
        handle_interrupt(out, [r1], [], counters, quiet=True)
    with open(out) as f:
        data = json.load(f)
    assert data["interrupted"] is True


def test_interrupt_contains_only_partial_results(
    tmp_path: object,
) -> None:
    """Only repos processed before interrupt appear in output."""
    out = str(tmp_path) + "/output.json"  # type: ignore[operator]
    r1 = make_stale_result("init.el", "o1", "r1", "sha1")
    r2 = make_stale_result("soma-a.el", "o2", "r2", "sha2")
    counters = make_counters()
    with pytest.raises(SystemExit, match="1"):
        handle_interrupt(out, [r1, r2], [], counters, quiet=True)
    with open(out) as f:
        data = json.load(f)
    assert len(data["results"]) == 2
    repos = [r["repo_url"] for r in data["results"]]
    assert "https://github.com/o1/r1" in repos
    assert "https://github.com/o2/r2" in repos


def test_interrupt_exits_code_1(tmp_path: object) -> None:
    """Handler exits with code 1."""
    out = str(tmp_path) + "/output.json"  # type: ignore[operator]
    counters = make_counters()
    with pytest.raises(SystemExit, match="1"):
        handle_interrupt(out, [], [], counters, quiet=True)


def test_interrupt_stdout_mode(capsys: object) -> None:
    """Handler writes to stdout when output_file is '-'."""
    counters = make_counters()
    r1 = make_stale_result("init.el", "o", "r", "sha1")
    with pytest.raises(SystemExit, match="1"):
        handle_interrupt("-", [r1], [], counters, quiet=True)
    captured = capsys.readouterr()  # type: ignore[union-attr]
    data = json.loads(captured.out)
    assert data["interrupted"] is True


def test_early_interrupt_no_output_file(tmp_path: object) -> None:
    """Pre-loop interrupt creates no output file and exits code 1."""
    out = str(tmp_path) + "/output.json"  # type: ignore[operator]
    with pytest.raises(SystemExit, match="1"):
        handle_early_interrupt()
    assert not os.path.exists(out)


def test_interrupt_prints_message(
    tmp_path: object, capsys: object,
) -> None:
    """Handler prints interrupt message to stderr."""
    out = str(tmp_path) + "/output.json"  # type: ignore[operator]
    counters = make_counters()
    with pytest.raises(SystemExit, match="1"):
        handle_interrupt(out, [], [], counters, quiet=False)
    captured = capsys.readouterr()  # type: ignore[union-attr]
    assert "Partial results written to" in captured.err
