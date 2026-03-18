#!/usr/bin/env python3
"""Tests for atomic file writing, stdout mode, and existence check."""
from __future__ import annotations

import os
import stat

import pytest

from find_stale_soma_inits.types import OutputData
from find_stale_soma_inits.writer import check_output_exists, write_output


def _make_output_data() -> OutputData:
    """Create a minimal OutputData for testing."""
    return OutputData(results=[], errors=[])


def test_atomic_write_creates_file(tmp_path: object) -> None:
    """Atomic write creates the output file with correct content."""
    out = str(tmp_path) + "/output.json"  # type: ignore[operator]
    write_output(out, _make_output_data())
    assert os.path.exists(out)
    with open(out) as f:
        content = f.read()
    assert '"results": []' in content
    assert '"errors": []' in content


def test_atomic_write_removes_temp_file(tmp_path: object) -> None:
    """After atomic write, no temp files remain in the directory."""
    out = str(tmp_path) + "/output.json"  # type: ignore[operator]
    write_output(out, _make_output_data())
    remaining = os.listdir(str(tmp_path))
    assert remaining == ["output.json"]


def test_eexist_keeps_temp_file(tmp_path: object) -> None:
    """When output file already exists at link time, temp is kept."""
    out = str(tmp_path) + "/output.json"  # type: ignore[operator]
    with open(out, "w") as f:
        f.write("existing")
    with pytest.raises(SystemExit, match="1"):
        write_output(out, _make_output_data())
    files = os.listdir(str(tmp_path))
    assert len(files) == 2
    tmp_files = [f for f in files if f.startswith(".tmp-output-")]
    assert len(tmp_files) == 1


def test_stdout_mode_writes_to_stdout(capsys: object) -> None:
    """Stdout mode writes JSON to stdout without creating files."""
    write_output("-", _make_output_data())
    captured = capsys.readouterr()  # type: ignore[union-attr]
    assert '"results": []' in captured.out
    assert '"errors": []' in captured.out


def test_early_check_detects_existing_file(tmp_path: object) -> None:
    """Early existence check exits when file exists."""
    out = str(tmp_path) + "/output.json"  # type: ignore[operator]
    with open(out, "w") as f:
        f.write("existing")
    with pytest.raises(SystemExit, match="1"):
        check_output_exists(out)


def test_early_check_skipped_for_stdout() -> None:
    """Early existence check is skipped when OUTPUT_FILE is '-'."""
    check_output_exists("-")


def test_output_file_permissions(tmp_path: object) -> None:
    """Output file permissions follow the process umask."""
    out = str(tmp_path) + "/output.json"  # type: ignore[operator]
    current_umask = os.umask(0o022)
    os.umask(current_umask)
    write_output(out, _make_output_data())
    expected_mode = 0o666 & ~current_umask
    actual_mode = stat.S_IMODE(os.stat(out).st_mode)
    assert actual_mode == expected_mode
