#!/usr/bin/env python3
"""One-line pitch tagline entry for make.fun.

Writes the tagline to ``entry.txt`` in ``$MAKEFUN_OUTPUT_DIR`` (falling
back to ``/output``, where the grader reads it) and prints it to stdout.

Standard library only, so it runs unchanged in a bare Python image.
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

LINE = "It builds while you sleep, submits before deadlines, and brings home the bounty."

DEFAULT_OUTPUT_DIR = "/output"
ENTRY_FILENAME = "entry.txt"


def resolve_output_dir(env: dict[str, str] | None = None) -> Path:
    """Return the directory the grader expects ``entry.txt`` in.

    An unset *or empty* ``MAKEFUN_OUTPUT_DIR`` falls back to ``/output``;
    an empty string would otherwise make directory creation fail with a
    confusing error instead of writing the entry anywhere useful.
    """
    environ = os.environ if env is None else env
    configured = environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    return Path(configured or DEFAULT_OUTPUT_DIR)


def write_entry(output_dir: Path, line: str = LINE) -> Path:
    """Write ``line`` plus a trailing newline to ``entry.txt`` atomically.

    The text goes to a temporary file in the same directory first and is
    then renamed over ``entry.txt``, so a crash or kill mid-write can
    never leave the grader a truncated or half-written entry. The
    newline is pinned to ``\\n`` regardless of platform.
    """
    if not line or "\n" in line or "\r" in line:
        raise ValueError("tagline must be a single non-empty line")

    output_dir.mkdir(parents=True, exist_ok=True)
    entry_path = output_dir / ENTRY_FILENAME

    fd, tmp_name = tempfile.mkstemp(
        dir=output_dir, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(line + "\n")
        # mkstemp creates mode 0600; restore the usual readable mode a
        # plain open() would have produced, in case the grader reads
        # entry.txt as a different user than the one running this.
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, entry_path)
    except BaseException:
        # Never leave the staging file behind on failure; the previous
        # entry.txt (if any) is untouched because the rename is last.
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    return entry_path


def main() -> int:
    try:
        write_entry(resolve_output_dir())
    except (OSError, ValueError) as exc:
        print(f"error: could not write {ENTRY_FILENAME}: {exc}", file=sys.stderr)
        return 1
    print(LINE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
