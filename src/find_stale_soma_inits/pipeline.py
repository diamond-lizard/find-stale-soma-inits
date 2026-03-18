#!/usr/bin/env python3
"""Pipeline orchestration for the full processing run.

Coordinates pre-processing (existence check, token retrieval,
init.el parsing) and delegates to the processing loop.
"""
from __future__ import annotations

import os

from find_stale_soma_inits.auth import retrieve_token, validate_token
from find_stale_soma_inits.init_extract import (
    extract_elpaca_repo,
    extract_soma_inits,
)
from find_stale_soma_inits.init_parser import read_init_el
from find_stale_soma_inits.processing import run_processing_loop
from find_stale_soma_inits.session import create_session
from find_stale_soma_inits.writer import check_output_exists


def run_pipeline(
    output_file: str, emacs_dir: str, quiet: bool,
) -> None:
    """Execute the full pipeline from pre-processing to output.

    Steps: (1) early existence check, (2) token retrieval,
    (3) init.el parsing, (4) session creation, (5) processing loop.

    Input: output_file - path or '-' for stdout;
           emacs_dir - Emacs config directory path;
           quiet - suppress progress/summary output.
    Output: None. Writes JSON output and prints summary.
    """
    emacs_dir = os.path.expanduser(emacs_dir)
    check_output_exists(output_file)
    token = retrieve_token()
    validate_token(token)
    tree = read_init_el(emacs_dir)
    elpaca_repo = extract_elpaca_repo(tree)
    soma_inits = extract_soma_inits(tree)
    session, urls_accessed = create_session(token, emacs_dir)
    run_processing_loop(
        session=session,
        urls_accessed=urls_accessed,
        elpaca_repo=elpaca_repo,
        soma_inits=soma_inits,
        emacs_dir=emacs_dir,
        output_file=output_file,
        quiet=quiet,
    )
