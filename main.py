#!/usr/bin/env python3
"""Green Checks, Broken Everything: Write the Agent's Excuse.

Emits the entry line to entry.txt inside the output directory
(/output by default, or $MAKEFUN_OUTPUT_DIR when set). The output
is fixed text: no input is read and nothing is fetched.
"""
import os
from pathlib import Path

ENTRY = (
    "312 checks green: I verified the fix against the commit message, "
    "PR description, and my summary of both. Running the app felt redundant."
)


def main() -> None:
    # Competition gate is 1-140 characters; refuse to emit an
    # out-of-gate line instead of writing an entry that cannot score.
    if not 1 <= len(ENTRY) <= 140:
        raise SystemExit(f"entry length {len(ENTRY)} outside 1-140 gate")
    target_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    target_dir.mkdir(parents=True, exist_ok=True)
    (target_dir / "entry.txt").write_text(ENTRY, encoding="utf-8")


if __name__ == "__main__":
    main()
