#!/usr/bin/env python3
"""Entry program for "Just One More Dependency".

An agent pleads for one final package, the one covering the gap every
other dependency assumed a sibling had covered. The line lands in
/output/entry.txt, inside the gate of 1 to 200 UTF-8 characters on one
line. Pure standard library, offline, and byte-for-byte deterministic.
"""

import os
import shutil
import sys
import tempfile

PLEA = (
    "I swear this is the last one: it does the one thing my other 4,000 "
    "dependencies all assumed one of the others was doing."
)
GATE_LIMIT = 200
DESTINATION = "/output"
FILENAME = "entry.txt"


def check_gate(candidate):
    """Refuse anything the sealed scorer would refuse."""
    if not candidate.strip():
        raise ValueError("the plea is blank")
    if "\n" in candidate or "\r" in candidate:
        raise ValueError("the plea must stay on one line")
    if len(candidate) > GATE_LIMIT:
        raise ValueError(
            f"the plea runs {len(candidate)} characters; "
            f"the gate stops at {GATE_LIMIT}"
        )
    candidate.encode("utf-8")


def empty_folder(folder):
    """Clear the contents, keep the folder: the grader may mount it."""
    for entry in os.listdir(folder):
        target = os.path.join(folder, entry)
        if os.path.isdir(target) and not os.path.islink(target):
            shutil.rmtree(target)
        else:
            os.unlink(target)


def stage_text(folder, text):
    descriptor, staging = tempfile.mkstemp(
        dir=folder, prefix=".staging-", suffix=".tmp"
    )
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as sink:
            sink.write(text + "\n")
    except BaseException:
        if os.path.exists(staging):
            os.unlink(staging)
        raise
    return staging


def publish(folder, staging):
    os.chmod(staging, 0o644)
    os.replace(staging, os.path.join(folder, FILENAME))


def run():
    check_gate(PLEA)
    os.makedirs(DESTINATION, exist_ok=True)
    empty_folder(DESTINATION)
    publish(DESTINATION, stage_text(DESTINATION, PLEA))
    return 0


if __name__ == "__main__":
    sys.exit(run())
