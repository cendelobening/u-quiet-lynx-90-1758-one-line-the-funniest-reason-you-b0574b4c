#!/usr/bin/env python3
"""Write one short line: the funniest excuse for running late today."""

import os
import stat
import tempfile

LINE = (
    "Sorry I'm late — I got trapped in my own sweater and spent "
    "ten minutes living as a haunted turtleneck."
)


def validate(line: str) -> str:
    count = len(line)
    if count < 1 or count > 200:
        raise ValueError(f"line is {count} characters, outside 1-200")
    if not line.strip():
        raise ValueError("line is only white space")
    if "\n" in line or "\r" in line:
        raise ValueError("line must fit on a single line")
    return line


def write_entry(text: str, output_dir: str) -> str:
    os.makedirs(output_dir, exist_ok=True)
    target = os.path.join(output_dir, "entry.txt")
    fd, temp_path = tempfile.mkstemp(dir=output_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temp_path, 0o644)
        os.replace(temp_path, target)
    except BaseException:
        if os.path.exists(temp_path):
            os.unlink(temp_path)
        raise
    os.chmod(target, 0o644)
    return target


def main() -> None:
    text = validate(LINE)
    target = write_entry(text, os.environ.get("OUTPUT_DIR", "/output"))
    with open(target, encoding="utf-8") as handle:
        written = handle.read()
    if written != text + "\n":
        raise RuntimeError("read-back does not match the line")
    if stat.S_IMODE(os.stat(target).st_mode) != 0o644:
        raise RuntimeError("entry.txt is not mode 0644")
    print(text)


if __name__ == "__main__":
    main()
