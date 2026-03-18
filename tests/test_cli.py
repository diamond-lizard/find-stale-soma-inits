#!/usr/bin/env python3
"""Tests for CLI argument parsing and basic behavior."""
from __future__ import annotations

from click.testing import CliRunner

from find_stale_soma_inits.cli import main


def _runner() -> CliRunner:
    """Create a CliRunner instance."""
    return CliRunner()


def test_no_arguments_exits_code_2() -> None:
    """Calling with no arguments produces usage error (exit code 2)."""
    result = _runner().invoke(main, [])
    assert result.exit_code == 2


def test_help_exits_code_0() -> None:
    """--help prints usage information and exits with code 0."""
    result = _runner().invoke(main, ["--help"])
    assert result.exit_code == 0
    assert "OUTPUT_FILE" in result.output


def test_quiet_flag_accepted() -> None:
    """--quiet flag is accepted without error."""
    result = _runner().invoke(main, ["--quiet", "--help"])
    assert result.exit_code == 0


def test_emacs_dir_accepts_custom_path() -> None:
    """--emacs-dir accepts a custom path."""
    result = _runner().invoke(main, ["--emacs-dir", "/tmp", "--help"])
    assert result.exit_code == 0


def test_output_format_json_accepted() -> None:
    """--output-format json is accepted."""
    result = _runner().invoke(main, ["--output-format", "json", "--help"])
    assert result.exit_code == 0


def test_invalid_output_format_rejected() -> None:
    """An invalid --output-format value is rejected."""
    result = _runner().invoke(main, ["--output-format", "xml", "out.json"])
    assert result.exit_code == 2
    assert "Invalid value" in result.output or "invalid" in result.output.lower()


def test_existing_output_file_exits_code_1(tmp_path: object) -> None:
    """Calling with an existing OUTPUT_FILE produces exit code 1."""
    out = str(tmp_path) + "/output.json"  # type: ignore[operator]
    with open(out, "w") as f:
        f.write("existing")
    result = _runner().invoke(main, [out])
    assert result.exit_code == 1
