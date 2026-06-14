"""Command-line interface for DScleaner."""

from __future__ import annotations

import argparse
import os
import sys

from . import __version__
from .cleaner import delete_files, find_ds_store


def _human_size(num_bytes: int) -> str:
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} GB"


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dscleaner",
        description="Find and delete macOS .DS_Store files.",
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=os.path.expanduser("~"),
        help="Directory to scan recursively (default: your home directory).",
    )
    parser.add_argument(
        "-n", "--dry-run", action="store_true",
        help="List matches without deleting anything.",
    )
    parser.add_argument(
        "-y", "--yes", action="store_true",
        help="Skip the confirmation prompt.",
    )
    parser.add_argument(
        "-q", "--quiet", action="store_true",
        help="Only print the final summary.",
    )
    parser.add_argument(
        "-v", "--verbose", action="store_true",
        help="Print each file as it is deleted.",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    root = os.path.abspath(os.path.expanduser(args.path))
    if not os.path.isdir(root):
        print(f"dscleaner: not a directory: {root}", file=sys.stderr)
        return 2

    if not args.quiet:
        print(f"Scanning {root} ...")

    walk = find_ds_store(root)
    paths = walk.paths

    if not paths:
        if not args.quiet:
            print("Nothing to clean — no .DS_Store files found.")
        return 0

    if args.verbose or args.dry_run:
        for path in paths:
            print(path)

    if args.dry_run:
        print(f"Dry run: {len(paths)} .DS_Store file(s) would be deleted.")
        return 0

    if not args.yes:
        try:
            answer = input(f"Delete {len(paths)} .DS_Store file(s)? [y/N] ")
        except (EOFError, KeyboardInterrupt):
            print("\nAborted.")
            return 1
        if answer.strip().lower() not in ("y", "yes"):
            print("Aborted.")
            return 1

    result = delete_files(paths)

    summary = (
        f"Deleted {result.deleted}, freed {_human_size(result.freed_bytes)}, "
        f"skipped {len(result.skipped)} (no permission)"
    )
    if walk.unreadable:
        summary += f", {len(walk.unreadable)} unreadable dir(s)"
    print(summary)

    return 0 if not result.skipped else 1


if __name__ == "__main__":
    sys.exit(main())
