#!/usr/bin/env python3
"""news-image-20261203: emit the finished front page.

The newspaper front page for Thursday 3 December 2026 ("THE WORLD",
lead story: the Russian strike on a Kyiv shopping mall, plus Hormuz,
Bitcoin and Nepal) was drawn at build time and ships in this
repository as entry.png. The grading container runs with the standard
library only and no network access, so this program does the one thing
the run needs: copy that finished image to the output directory,
byte for byte, unchanged.

It checks the file first (PNG signature and the competition's size
cap), then copies it and confirms the copy landed at the same size.
Two runs produce identical bytes.
"""

import os
import shutil
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
SIZE_LIMIT = 1_048_576  # bytes, the competition's cap


def fail(message):
    print("error:", message, file=sys.stderr)
    return 1


def main():
    # The source lives next to this file, not in the working directory:
    # the grader runs from cwd=/ with the repo read-only, so a relative
    # "entry.png" would not resolve. __file__ always points at the repo.
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")

    with open(source, "rb") as handle:
        signature = handle.read(len(PNG_SIGNATURE))
    if signature != PNG_SIGNATURE:
        return fail("entry.png does not start with the PNG signature")

    size = os.path.getsize(source)
    if size > SIZE_LIMIT:
        return fail(f"entry.png is {size} bytes, over the {SIZE_LIMIT} byte cap")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, target)

    written = os.path.getsize(target)
    if written != size:
        return fail(f"copy is {written} bytes, expected {size}")
    print(f"wrote {target} ({written} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
