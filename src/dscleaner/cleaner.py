"""Core logic for locating and deleting .DS_Store files.

This module is intentionally free of prompts and printing so it stays easy to
unit test. The CLI layer (cli.py) handles user interaction and reporting.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator

DS_STORE = ".DS_Store"


@dataclass
class WalkResult:
    """Paths found, plus directories that could not be read."""

    paths: list[Path] = field(default_factory=list)
    unreadable: list[Path] = field(default_factory=list)


@dataclass
class DeleteResult:
    """Outcome of a delete pass."""

    deleted: int = 0
    freed_bytes: int = 0
    skipped: list[Path] = field(default_factory=list)


def find_ds_store(root: os.PathLike[str] | str) -> WalkResult:
    """Recursively collect every .DS_Store file under ``root``.

    Directories that raise an error during traversal (e.g. permission denied)
    are recorded in ``unreadable`` rather than aborting the walk.
    """
    result = WalkResult()

    def on_error(err: OSError) -> None:
        target = getattr(err, "filename", None)
        result.unreadable.append(Path(target) if target else Path(str(err)))

    for dirpath, _dirnames, filenames in os.walk(root, onerror=on_error):
        if DS_STORE in filenames:
            result.paths.append(Path(dirpath) / DS_STORE)

    return result


def iter_ds_store(root: os.PathLike[str] | str) -> Iterator[Path]:
    """Yield .DS_Store paths under ``root`` (errors swallowed)."""
    yield from find_ds_store(root).paths


def delete_files(paths: list[Path]) -> DeleteResult:
    """Delete each path, tallying freed bytes and skipping unremovable files."""
    result = DeleteResult()
    for path in paths:
        try:
            size = path.stat().st_size
        except OSError:
            size = 0
        try:
            path.unlink()
        except OSError:
            result.skipped.append(path)
            continue
        result.deleted += 1
        result.freed_bytes += size
    return result
