#!/usr/bin/env python3
"""CLI entry point for find-stale-soma-inits."""
from __future__ import annotations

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
    """Find soma-init files pinned to stale commits."""
    click.echo(f"Output: {output_file}, Emacs dir: {emacs_dir}")
