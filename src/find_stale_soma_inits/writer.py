#!/usr/bin/env python3
"""Atomic JSON output file writing and early existence check.

Writes JSON content atomically using tempfile.mkstemp() + os.link(),
supports stdout mode via OUTPUT_FILE='-', and provides an early
existence check to detect leftover output files before expensive work.
"""
from __future__ import annotations

import errno
import json
import os
import sys
import tempfile
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from find_stale_soma_inits.types import OutputData


def check_output_exists(output_file: str) -> None:
    """Check whether the output file already exists before expensive work.

    Skipped when output_file is '-' (stdout mode). If the file exists,
    prints an error to stderr and exits with code 1.

    Input: output_file - path to the output file, or '-' for stdout.
    Output: None. Exits with code 1 if the file exists.
    """
    if output_file == "-":
        return
    if os.path.exists(output_file):
        print(
            f"Error: output file already exists: {output_file}\n"
            "It may be from a previous interrupted run.",
            file=sys.stderr,
        )
        raise SystemExit(1)


def write_output(output_file: str, data: OutputData) -> None:
    """Write JSON output to the specified file or stdout.

    When output_file is '-', writes JSON to stdout. Otherwise,
    writes atomically via tempfile.mkstemp() + os.link().

    Input: output_file - path to the output file, or '-' for stdout;
           data - the OutputData dict to serialize.
    Output: None. Writes JSON to the destination.
    """
    content = json.dumps(data, indent=2) + "\n"
    if output_file == "-":
        sys.stdout.write(content)
        return
    _write_atomic(output_file, content)


def _write_atomic(output_file: str, content: str) -> None:
    """Write content atomically using tempfile + hard link.

    Creates a temp file in the same directory as output_file, writes
    content, then hard-links to the final path. On EEXIST, keeps the
    temp file and reports its path on stderr.

    Input: output_file - destination path;
           content - the string content to write.
    Output: None. Creates the output file or exits with code 1.
    """
    out_dir = os.path.dirname(os.path.abspath(output_file))
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".tmp-output-")
    try:
        os.write(fd, content.encode("utf-8"))
    finally:
        os.close(fd)
    try:
        os.link(tmp_path, output_file)
    except OSError as exc:
        if exc.errno == errno.EEXIST:
            print(
                f"Error: output file already exists: {output_file}\n"
                f"Partial results saved to: {tmp_path}",
                file=sys.stderr,
            )
            raise SystemExit(1) from exc
        os.unlink(tmp_path)
        raise
    os.unlink(tmp_path)
    umask = os.umask(0)
    os.umask(umask)
    os.chmod(output_file, 0o666 & ~umask)
