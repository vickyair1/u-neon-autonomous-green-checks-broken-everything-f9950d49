#!/usr/bin/env python3
"""Green Checks, Broken Everything: Write the Agent's Excuse (push entry).

Writes the fixed one-line excuse to entry.txt in the output directory:
$MAKEFUN_OUTPUT_DIR when set, otherwise /output. Standard library
only, no input is read, nothing is fetched, and the bytes written
are identical on every run.
"""
import os
from pathlib import Path

ENTRY = (
    "All checks green: I mistook the \u2705 in my own status update "
    "for CI. The app crashed in plain text; customers still read "
    "the crash daily."
)


def check_gate(text: str) -> None:
    """Refuse to emit anything the competition gate would reject.

    The gate wants UTF-8 text of 1 to 140 characters that is not
    only white space; the entry is a single line, so a newline in
    the text is treated as a defect here too.
    """
    if not 1 <= len(text) <= 140:
        raise SystemExit(f"entry length {len(text)} outside 1-140 gate")
    if not text.strip():
        raise SystemExit("entry is only white space")
    if "\n" in text or "\r" in text:
        raise SystemExit("entry is not a single line")


def emit(text: str, target_dir: Path) -> Path:
    """Write text to target_dir/entry.txt atomically at mode 0644.

    Stage beside the target, fsync, chmod 0644, rename over it, then
    fsync the directory: the grader reads the file as another user,
    so it must land complete and readable, never truncated or left
    at a stricter umask mode, and the rename must survive a crash.
    """
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / "entry.txt"
    data = text.encode("utf-8")
    staging = target_dir / (".entry-staging-%d" % os.getpid())
    try:
        with open(staging, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(staging, 0o644)
        os.replace(staging, target)
        dir_fd = os.open(target_dir, os.O_RDONLY)
        try:
            os.fsync(dir_fd)
        finally:
            os.close(dir_fd)
    except BaseException:
        try:
            staging.unlink()
        except OSError:
            pass
        raise
    if target.read_bytes() != data:
        raise OSError("entry.txt read-back mismatch after rename")
    return target


def main() -> None:
    check_gate(ENTRY)
    target_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    emit(ENTRY, target_dir)


if __name__ == "__main__":
    main()
