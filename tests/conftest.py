#!/usr/bin/env python3
"""Shared helpers for integration tests."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

TESTS_DIR = Path(__file__).parent
TEST_EMACS_DIR = str(TESTS_DIR / "data" / ".emacs.d")

HAS_PASS = shutil.which("pass") is not None


def pass_entry_exists() -> bool:
    """Check if the expected pass entry is available.

    Input: None.
    Output: True if the pass entry exists, False otherwise.
    """
    if not HAS_PASS:
        return False
    result = subprocess.run(
        ["pass", "ls", "github.com/fgpat/public-repos-only"],
        capture_output=True, text=True, timeout=10, check=False,
    )
    return result.returncode == 0


PASS_ENTRY_EXISTS = pass_entry_exists()
SKIP_MSG = "pass entry not available"


def run_and_load(tmp_path: Path) -> dict[str, object]:
    """Run the full CLI tool against test data and return parsed JSON.

    Invokes the CLI with --quiet against tests/data/.emacs.d/,
    writes output to a temporary file, and parses the JSON.

    Input: tmp_path - temporary directory for the output file.
    Output: Parsed JSON dict from the output file.
    """
    from click.testing import CliRunner

    from find_stale_soma_inits.cli import main

    out = str(tmp_path / "output.json")
    runner = CliRunner()
    result = runner.invoke(main, [
        out, "--emacs-dir", TEST_EMACS_DIR, "--quiet",
    ])
    assert result.exit_code == 0, result.output
    with open(out, encoding="utf-8") as f:
        return json.load(f)
