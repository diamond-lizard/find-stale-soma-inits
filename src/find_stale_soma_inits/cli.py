#!/usr/bin/env python3
"""CLI entry point for find-stale-soma-inits.

Defines the click command and orchestrates the full pipeline:
pre-processing, repo checking, output writing, and summary.
"""
from __future__ import annotations

import sys

import click


@click.command()
@click.argument("output_file")
@click.option(
    "--emacs-dir",
    default="~/.emacs.d/",
    help="Path to Emacs configuration directory.",
)
@click.option(
    "--output-format",
    default="json",
    type=click.Choice(["json"]),
    help="Output format (default: json).",
)
@click.option(
    "--quiet",
    is_flag=True,
    default=False,
    help="Suppress progress and summary output.",
)
def main(
    output_file: str,
    emacs_dir: str,
    output_format: str,
    quiet: bool,
) -> None:
    """Find soma-init files pinned to stale commits.

    OUTPUT_FILE is the path to write JSON results, or '-' for stdout.
    """
    try:
        _run(output_file, emacs_dir, quiet)
    except KeyboardInterrupt:
        _handle_keyboard_interrupt()


def _run(output_file: str, emacs_dir: str, quiet: bool) -> None:
    """Execute the full pipeline.

    Input: output_file - path or '-'; emacs_dir - Emacs config dir;
           quiet - suppress output.
    Output: None. Writes JSON and exits.
    """
    from find_stale_soma_inits.pipeline import run_pipeline

    run_pipeline(output_file, emacs_dir, quiet)


def _handle_keyboard_interrupt() -> None:
    """Handle KeyboardInterrupt at the top level.

    Prints 'Interrupted.' and exits with code 1.
    This handles interrupts before the processing loop begins.
    Interrupts during processing are caught inside the pipeline.
    """
    print("Interrupted.", file=sys.stderr)
    raise SystemExit(1)
