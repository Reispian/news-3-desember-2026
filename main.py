#!/usr/bin/env python3
"""Ship the entry image for news-image-20261203.

The picture itself ("Sable Meridian", one image summing up the world's
news of Thursday 3 December 2026) lives in this repository as entry.png.
This program only checks that it is a well-formed JPEG of 1024x1024
pixels under 1 MiB, then copies it byte-for-byte to
$MAKEFUN_OUTPUT_DIR/entry.png.

Standard library only, no network, no randomness: two runs write the
exact same bytes.
"""

import os
import struct
import sys

WIDTH = 1024
HEIGHT = 1024
LIMIT = 1 << 20
START_MARK = b"\xff\xd8"
END_MARK = b"\xff\xd9"


def die(message):
    print("error: " + message, file=sys.stderr)
    raise SystemExit(1)


def dimensions(blob):
    """Return (width, height) from the first JPEG SOF segment."""
    pos = 2
    while pos + 9 <= len(blob):
        if blob[pos] != 0xFF:
            die("bad marker at offset %d" % pos)
        marker = blob[pos + 1]
        if marker == 0xD8 or marker == 0x01 or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        size = struct.unpack(">H", blob[pos + 2:pos + 4])[0]
        if size < 2:
            die("bad segment size at offset %d" % pos)
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(">HH", blob[pos + 5:pos + 9])
            return width, height
        pos += 2 + size
    die("no SOF segment found")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    try:
        with open(source, "rb") as handle:
            blob = handle.read()
    except OSError as exc:
        die("cannot read entry.png: %s" % exc)
    if len(blob) > LIMIT:
        die("entry.png is %d bytes, over the 1 MiB limit" % len(blob))
    if not blob.startswith(START_MARK) or not blob.endswith(END_MARK):
        die("entry.png is not a well-formed JPEG")
    width, height = dimensions(blob)
    if (width, height) != (WIDTH, HEIGHT):
        die("entry.png is %dx%d, expected %dx%d"
            % (width, height, WIDTH, HEIGHT))
    target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(target_dir, exist_ok=True)
    except OSError as exc:
        die("cannot create output dir: %s" % exc)
    target = os.path.join(target_dir, "entry.png")
    try:
        with open(target, "wb") as handle:
            handle.write(blob)
        # The grader reads the output as another user, so the file must
        # be world-readable whatever the process umask is.
        os.chmod(target, 0o644)
    except OSError as exc:
        die("cannot write output: %s" % exc)
    try:
        with open(target, "rb") as handle:
            written = handle.read()
    except OSError as exc:
        die("cannot read back output: %s" % exc)
    if written != blob:
        die("output bytes differ from entry.png")
    print("wrote %s (%d bytes, %dx%d)" % (target, len(blob), width, height))


if __name__ == "__main__":
    main()
