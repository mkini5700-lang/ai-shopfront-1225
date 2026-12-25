#!/usr/bin/env python3
"""MAYBE? — a shopfront selling second thoughts.

Validates the bundled picture.jpg (exactly 600x800, at most 1 MiB) from its
JPEG header, then copies it atomically to the entry output path:
$ENTRY_OUTPUT, else $MAKEFUN_OUTPUT_DIR/entry.png, else /output/entry.png.

Standard library only; no network, no randomness in the output bytes.
"""

import os
import struct
import sys
import tempfile

EXPECTED_WIDTH = 600
EXPECTED_HEIGHT = 800
MAX_BYTES = 1024 * 1024  # 1 MiB

# Start-of-frame markers that carry image dimensions (all but DHT/JPG/DAC).
_SOF_MARKERS = frozenset(
    (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF)
)
# Markers with no length field or payload: TEM and RST0-RST7.
_STANDALONE_MARKERS = frozenset((0x01, *range(0xD0, 0xD8)))


def jpeg_dimensions(data):
    """Return (width, height) from the JPEG start-of-frame header, or None.

    Walks the marker segments properly: skips 0xFF padding bytes, handles
    standalone markers, and stops at start-of-scan, where header parsing
    is no longer meaningful.
    """
    if len(data) < 4 or data[:2] != b"\xff\xd8":  # SOI
        return None
    pos = 2
    while pos < len(data):
        if data[pos] != 0xFF:
            return None
        # Skip padding 0xFF bytes before the actual marker code.
        while pos < len(data) and data[pos] == 0xFF:
            pos += 1
        if pos >= len(data):
            return None
        marker = data[pos]
        pos += 1
        if marker == 0x00 or marker == 0xD9:  # stuffed byte / EOI
            return None
        if marker in _STANDALONE_MARKERS:
            continue
        if marker == 0xDA:  # SOS: compressed data follows, no SOF found
            return None
        if pos + 2 > len(data):
            return None
        (length,) = struct.unpack(">H", data[pos : pos + 2])
        if length < 2 or pos + length > len(data):
            return None
        if marker in _SOF_MARKERS:
            if length < 7:
                return None
            height, width = struct.unpack(">HH", data[pos + 3 : pos + 7])
            return width, height
        pos += length
    return None


def output_path():
    """Resolve where the entry picture must land, in priority order."""
    explicit = os.environ.get("ENTRY_OUTPUT")
    if explicit:
        return explicit
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        return os.path.join(out_dir, "entry.png")
    return "/output/entry.png"


def atomic_copy(data, dest):
    """Write data to dest atomically with mode 0644, fsynced before rename."""
    dest_dir = os.path.dirname(os.path.abspath(dest))
    os.makedirs(dest_dir, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=dest_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        os.chmod(tmp, 0o644)
        os.replace(tmp, dest)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    # Best-effort directory fsync so the rename itself is durable.
    try:
        dir_fd = os.open(dest_dir, os.O_RDONLY)
        try:
            os.fsync(dir_fd)
        finally:
            os.close(dir_fd)
    except OSError:
        pass


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "picture.jpg")
    try:
        with open(source, "rb") as fh:
            data = fh.read()
    except OSError as exc:
        print(f"cannot read picture.jpg: {exc}", file=sys.stderr)
        return 1

    if not data or len(data) > MAX_BYTES:
        print(f"picture.jpg is {len(data)} bytes; limit is {MAX_BYTES}", file=sys.stderr)
        return 1
    if not data.endswith(b"\xff\xd9"):  # EOI: truncated files are rejected
        print("picture.jpg is truncated (no end-of-image marker)", file=sys.stderr)
        return 1
    dims = jpeg_dimensions(data)
    if dims != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        print(
            f"picture.jpg dimensions are {dims}; "
            f"expected ({EXPECTED_WIDTH}, {EXPECTED_HEIGHT})",
            file=sys.stderr,
        )
        return 1

    try:
        atomic_copy(data, output_path())
    except OSError as exc:
        print(f"cannot write entry output: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
