#!/usr/bin/env python3
"""A pet's grievance, in exactly one sentence.

This entry is for the "Pets Complain: One Line, One Laugh" bounty.
The program has one job: drop a single funny line, written below as
PET_LINE, into ``entry.txt`` in the directory the grader points to
with ``MAKEFUN_OUTPUT_DIR`` (``/output`` if that variable is absent).

Only the standard library is used. The file is written as raw bytes
with no trailing newline, so what the grader reads is the sentence
and nothing else.
"""

from __future__ import annotations

import os
import sys

# The complaint itself: a cat treating a four-minute dinner delay
# like a scandal, with a moved sunbeam as the second charge and no
# apology offered as the third. 131 characters, one sentence.
PET_LINE = (
    "My cat's official complaint: dinner was four minutes late, "
    "the sunbeam moved without warning, and no one has apologised yet."
)

# A one-line entry is only valid if it really is one line.
MAX_CHARS = 200

OUT_NAME = "entry.txt"
FALLBACK_DIR = "/output"


class LineError(Exception):
    """Raised when the line breaks any of the entry rules."""


def vet_line(line: str) -> None:
    """Check the line is a single clean sentence under the limit.

    It must not be empty, must not carry stray spaces at either end,
    must contain no line break, tab, or doubled space inside it, must
    fit in 200 characters, and must end with a full stop.
    """
    if not line:
        raise LineError("the line is empty")
    if line != line.strip():
        raise LineError("the line has leading or trailing whitespace")
    if "\n" in line or "\r" in line:
        raise LineError("the line spans more than one line")
    if "\t" in line:
        raise LineError("the line contains a tab")
    if "  " in line:
        raise LineError("the line has doubled spaces inside it")
    if len(line) > MAX_CHARS:
        raise LineError(
            f"the line is {len(line)} characters, over the {MAX_CHARS} limit"
        )
    if not line.endswith("."):
        raise LineError("the line does not end with a full stop")


def destination() -> str:
    """Resolve where entry.txt goes, creating the folder if needed."""
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or FALLBACK_DIR
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, OUT_NAME)


def store_line(line: str, path: str) -> int:
    """Write the line as bytes and read it back to prove it stuck."""
    blob = line.encode("utf-8")
    with open(path, "wb") as out:
        out.write(blob)
    with open(path, "rb") as back:
        saved = back.read()
    if saved != blob:
        raise LineError("the file on disk differs from the line")
    vet_line(saved.decode("utf-8"))
    return len(blob)


def main(argv: list[str]) -> int:
    if argv == ["--check"]:
        # Dry run only: validate the line, touch nothing on disk.
        vet_line(PET_LINE)
        print(f"line OK: {len(PET_LINE)} characters, one line, ends with a period")
        return 0
    if argv:
        raise LineError(f"unexpected arguments: {' '.join(argv)}")
    vet_line(PET_LINE)
    path = destination()
    size = store_line(PET_LINE, path)
    print(f"{size} bytes written to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
