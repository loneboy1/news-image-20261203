#!/usr/bin/env python3
"""THE WORLD LEDGER — news-image-20261203 entry.

Validates the bundled front-page image (entry.png, JPEG bytes under the
.png name, as the competition rules allow) and copies it byte-for-byte
to the output directory, deterministically.

Usage:
    python3 main.py

The output directory is taken from the MAKEFUN_OUTPUT_DIR environment
variable when set, otherwise /output. Only the standard library is
used and no network access is performed.

The image is a fixed asset shipped with this entry: the program never
modifies, re-encodes, or re-renders it, so two runs always produce
identical bytes.
"""

import hashlib
import os
import struct
import sys

ENTRY_FILENAME = "entry.png"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024  # 1 MiB
JPEG_SOI = b"\xff\xd8"
JPEG_EOI = b"\xff\xd9"

# Markers that carry no length field and are skipped as single bytes.
_STANDALONE_MARKERS = {0x01} | set(range(0xD0, 0xD8))


def _fail(message):
    """Print an error to stderr and exit non-zero."""
    print(f"error: {message}", file=sys.stderr)
    return 1


def validate_jpeg(path):
    """Validate a JPEG file: SOI, segment walk, SOF size, EOI at end.

    Returns (width, height, sha256_hex) on success; raises ValueError
    with a human-readable reason on any failure.
    """
    with open(path, "rb") as handle:
        raw = handle.read()

    if len(raw) > MAX_BYTES:
        raise ValueError(
            f"{path} is {len(raw)} bytes, over the {MAX_BYTES} byte limit"
        )
    if len(raw) < 4:
        raise ValueError(f"{path} is too short to be a JPEG")
    if raw[:2] != JPEG_SOI:
        raise ValueError(f"{path} does not start with the JPEG SOI marker")
    if raw[-2:] != JPEG_EOI:
        raise ValueError(f"{path} does not end with the JPEG EOI marker")

    width = height = None
    offset = 2
    while offset + 4 <= len(raw):
        if raw[offset] != 0xFF:
            raise ValueError(
                f"expected a marker at offset {offset}, "
                f"found byte 0x{raw[offset]:02x}"
            )
        marker = raw[offset + 1]
        if marker == 0xFF:  # fill byte, stay on the same marker
            offset += 1
            continue
        if marker in _STANDALONE_MARKERS:
            offset += 2
            continue
        if marker == 0xD9:  # EOI
            break
        length = struct.unpack(">H", raw[offset + 2:offset + 4])[0]
        if length < 2:
            raise ValueError(
                f"segment 0xFF{marker:02X} has bad length {length}"
            )
        segment_end = offset + 2 + length
        if segment_end > len(raw):
            raise ValueError(
                f"segment 0xFF{marker:02X} runs past the end of the file"
            )
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0/1/2: baseline/extended/progressive
            if length < 7:
                raise ValueError("SOF segment too short for dimensions")
            precision = raw[offset + 4]
            if precision != 8:
                raise ValueError(f"unexpected sample precision {precision}")
            height, width = struct.unpack(
                ">HH", raw[offset + 5:offset + 9]
            )
        if marker == 0xDA:  # SOS: entropy-coded scan data follows.
            # The scan is raw bytes, not segments: walk it until the
            # next real marker, honouring 0xFF00 byte stuffing and
            # 0xFFD0-0xFFD7 restart markers.
            scan = segment_end
            while scan + 1 < len(raw):
                if raw[scan] != 0xFF:
                    scan += 1
                    continue
                nxt = raw[scan + 1]
                if nxt == 0x00 or 0xD0 <= nxt <= 0xD7 or nxt == 0xFF:
                    scan += 2
                    continue
                break
            offset = scan
            continue
        offset = segment_end

    if width is None or height is None:
        raise ValueError("no SOF segment found; dimensions unknown")
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            f"image is {width}x{height}, expected "
            f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )

    digest = hashlib.sha256(raw).hexdigest()
    return width, height, digest


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    entry_path = os.path.join(here, ENTRY_FILENAME)

    try:
        width, height, digest = validate_jpeg(entry_path)
    except (OSError, ValueError) as exc:
        return _fail(str(exc))

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(output_dir, exist_ok=True)
        destination = os.path.join(output_dir, ENTRY_FILENAME)
        with open(entry_path, "rb") as source, open(destination, "wb") as target:
            target.write(source.read())
    except OSError as exc:
        return _fail(f"could not write output: {exc}")

    # Confirm the copy is byte-identical to the validated source.
    with open(destination, "rb") as handle:
        copied_digest = hashlib.sha256(handle.read()).hexdigest()
    if copied_digest != digest:
        return _fail("output copy differs from validated entry.png")

    print(f"entry.png: {width}x{height}, sha256 {digest}")
    print(f"wrote {destination}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
