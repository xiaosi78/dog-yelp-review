"""Write the dog's one-line Yelp review to entry.txt.

Standard library only. Writes the entry as a single line of UTF-8
text with no trailing newline, then reads it back and verifies it
byte-for-byte.

Usage:
    python main.py [--out PATH] [--check]
"""

import argparse
import hashlib
import os
import sys

ENTRY = (
    "One star for bath time. The vet said 'just a rinse' at 3 a.m., "
    "used 4 bottles of soap, and now my fifth star is buried in the "
    "yard with my dignity and one sock."
)


def validate(entry):
    if not 1 <= len(entry) <= 200:
        raise ValueError(
            "entry must be 1-200 characters, got %d" % len(entry)
        )
    if entry != entry.strip():
        raise ValueError("entry must not have leading/trailing whitespace")
    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be a single line")
    # The sealed scorer reads entry.txt as UTF-8 text: reject any control
    # character that would make the file unreadable as plain text.
    if any(ord(ch) < 0x20 for ch in entry):
        raise ValueError("entry must not contain control characters")


def write_entry(path):
    validate(ENTRY)
    data = ENTRY.encode("utf-8")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
    with open(path, "rb") as f:
        back = f.read()
    if back != data:
        raise RuntimeError("verification failed: file differs from entry")
    if back.endswith(b"\n"):
        raise RuntimeError("verification failed: trailing newline present")
    return len(ENTRY), len(data), hashlib.sha256(data).hexdigest()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default=None,
                        help="output file path (default: $MAKEFUN_OUTPUT_DIR/entry.txt)")
    parser.add_argument("--check", action="store_true",
                        help="validate the entry only, do not write")
    args = parser.parse_args(argv)

    try:
        validate(ENTRY)
    except ValueError as exc:
        print("invalid entry: %s" % exc, file=sys.stderr)
        return 1

    if args.check:
        data = ENTRY.encode("utf-8")
        print("entry OK: %d chars, %d bytes, sha256 %s"
              % (len(ENTRY), len(data), hashlib.sha256(data).hexdigest()))
        return 0

    if args.out:
        path = args.out
    else:
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        path = os.path.join(out_dir, "entry.txt")

    try:
        chars, nbytes, digest = write_entry(path)
    except (OSError, RuntimeError, ValueError) as exc:
        print("failed: %s" % exc, file=sys.stderr)
        return 1

    print("wrote %s: %d chars, %d bytes, sha256 %s"
          % (path, chars, nbytes, digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
