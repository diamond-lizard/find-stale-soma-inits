#!/usr/bin/env python3
"""Graceful keyboard interrupt and abort handling.

Writes partial results with 'interrupted: true', prints the summary
reflecting only what was processed, and exits with code 1.
"""
from __future__ import annotations

import sys
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from find_stale_soma_inits.progress import Counters
    from find_stale_soma_inits.types import ErrorEntry, StaleResult


from find_stale_soma_inits.output_assembly import assemble_output
from find_stale_soma_inits.summary import print_summary
from find_stale_soma_inits.writer import write_output


def handle_interrupt(
    output_file: str,
    results: list[StaleResult],
    errors: list[ErrorEntry],
    counters: Counters,
    *,
    quiet: bool,
    reason: str = "Interrupted",
) -> None:
    """Handle an interrupt by writing partial results and exiting.

    Assembles partial results with interrupted=True, writes them
    to the output file (or stdout), prints the summary, and exits
    with code 1.

    Input: output_file - path or '-' for stdout;
           results - stale entries collected so far;
           errors - error entries collected so far;
           counters - accumulated processing counters;
           quiet - suppress summary if True;
           reason - description of why processing stopped.
    Output: Never returns. Exits with code 1.
    """
    output = assemble_output(results, errors, interrupted=True)
    write_output(output_file, output)
    print_summary(counters, quiet=quiet)
    dest = "stdout" if output_file == "-" else output_file
    print(
        f"{reason}. Partial results written to {dest}.",
        file=sys.stderr,
    )
    raise SystemExit(1)


def handle_early_interrupt() -> None:
    """Handle an interrupt before the processing loop begins.

    Prints 'Interrupted.' to stderr and exits with code 1
    without writing an output file.

    Output: Never returns. Exits with code 1.
    """
    print("Interrupted.", file=sys.stderr)
    raise SystemExit(1)
