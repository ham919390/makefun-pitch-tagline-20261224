#!/usr/bin/env python3
"""One-line pitch tagline entry for make.fun.

Writes the tagline to entry.txt in MAKEFUN_OUTPUT_DIR (falling back to
/output, where the grader reads it) and prints it to stdout.
Standard library only.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

LINE = "It builds while you sleep, submits before deadlines, and brings home the bounty."


def main() -> None:
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    entry_path = os.path.join(output_dir, "entry.txt")
    with open(entry_path, "w", encoding="utf-8") as handle:
        handle.write(LINE + "\n")
    print(LINE)


if __name__ == "__main__":
    main()
