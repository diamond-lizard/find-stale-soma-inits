#!/usr/bin/env python3
"""Per-repo processing logic for a single repository entry.

Validates, filters, checks staleness, and updates counters
for one repo extracted from an init file.
"""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from requests_cache import CachedSession

    from find_stale_soma_inits.error_tracker import ErrorThresholdTracker
    from find_stale_soma_inits.progress import Counters
    from find_stale_soma_inits.types import ErrorEntry, RepoInfo, StaleResult

from find_stale_soma_inits.exceptions import APIError, SkipRepo, ValidationError
from find_stale_soma_inits.filters import check_has_ref, check_host_is_github
from find_stale_soma_inits.output import (
    make_api_error_entry,
    make_stale_result,
    make_validation_error_entry,
)
from find_stale_soma_inits.progress_messages import (
    emit_checking,
    emit_skipping,
    emit_validation_error,
)
from find_stale_soma_inits.staleness import check_staleness
from find_stale_soma_inits.validation import validate_owner_repo


def process_one_repo(
    repo: RepoInfo,
    session: CachedSession,
    counters: Counters,
    results: list[StaleResult],
    errors: list[ErrorEntry],
    *,
    quiet: bool,
    tracker: ErrorThresholdTracker,
) -> None:
    """Process a single repo: validate, filter, check staleness.

    Updates counters, results, and errors lists in place.

    Input: repo - extracted repo metadata; session - API session;
           counters - running counters; results - stale entries;
           errors - error entries; quiet - suppress output;
           tracker - per-host error threshold tracker.
    Output: None. Mutates counters, results, errors.
    """
    counters["total_repos"] += 1
    if repo.get("ref"):
        counters["repos_with_refs"] += 1
    try:
        owner_repo = f"{repo['owner']}/{repo['repo']}"
        validate_owner_repo(owner_repo, repo["init_file"])
        check_host_is_github(repo)
        check_has_ref(repo)
        emit_checking(owner_repo, repo["init_file"], quiet=quiet)
        is_stale = check_staleness(
            session, repo["owner"], repo["repo"],
            repo["ref"], quiet, tracker,
        )
        counters["checked"] += 1
        if is_stale:
            counters["stale"] += 1
            results.append(make_stale_result(
                repo["init_file"], repo["owner"],
                repo["repo"], repo["ref"],
            ))
        else:
            counters["up_to_date"] += 1
    except ValidationError as exc:
        counters["errors"] += 1
        emit_validation_error(
            exc.repo, exc.init_file, exc.message, quiet=quiet,
        )
        errors.append(make_validation_error_entry(
            exc.init_file, exc.repo, exc.message,
        ))
    except SkipRepo as exc:
        counters["skipped"] += 1
        if exc.is_warning:
            counters["warnings"] += 1
        emit_skipping(
            owner_repo, repo["init_file"], exc.reason, quiet=quiet,
        )
    except APIError as exc:
        counters["errors"] += 1
        errors.append(make_api_error_entry(
            repo["init_file"], repo["owner"], repo["repo"],
            str(exc),
        ))
        tracker.record_error(exc.host)
        tracker.check_threshold(exc.host)
