#!/usr/bin/env python3
"""Validation of OWNER/REPO strings against GitHub naming conventions."""
from __future__ import annotations

import re

from find_stale_soma_inits.exceptions import ValidationError

_VALID_COMPONENT = re.compile(r"^[a-zA-Z0-9\-._]+$")


def validate_owner_repo(owner_repo: str, init_file: str) -> None:
    """Validate an OWNER/REPO string against GitHub naming rules.

    Splits on '/' and checks each component individually. Valid
    characters are alphanumeric, hyphens, dots, and underscores.

    Args:
        owner_repo: The OWNER/REPO string to validate.
        init_file: The init file name (for error context).

    Raises:
        ValidationError: If the string is invalid.
    """
    parts = owner_repo.split("/")
    if len(parts) != 2:
        raise ValidationError(
            owner_repo, init_file,
            f"Invalid OWNER/REPO (expected exactly one '/'): {owner_repo}",
        )
    _check_component(parts[0], "owner", owner_repo, init_file)
    _check_component(parts[1], "repo", owner_repo, init_file)


def _check_component(
    component: str, label: str, owner_repo: str, init_file: str,
) -> None:
    """Validate a single component (owner or repo name).

    Args:
        component: The owner or repo string.
        label: 'owner' or 'repo' (for error messages).
        owner_repo: The full OWNER/REPO string.
        init_file: The init file name.

    Raises:
        ValidationError: If the component is empty or has bad chars.
    """
    if not component:
        raise ValidationError(
            owner_repo, init_file,
            f"Invalid OWNER/REPO (empty {label}): {owner_repo}",
        )
    if not _VALID_COMPONENT.match(component):
        raise ValidationError(
            owner_repo, init_file,
            f"Invalid OWNER/REPO ({label} contains invalid characters): {owner_repo}",
        )
