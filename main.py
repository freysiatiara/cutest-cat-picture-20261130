"""Cutest Cat Picture Showdown — first entry.

The deliverable is a single picture: a tiny cream kitten mid-yawn,
wedged into a cardboard box too small for it, one paw draped over the
edge, in warm golden light. The picture was generated once as an
original AI image and is shipped as the asset ``cat.png`` next to this
script.

This program does one thing, deterministically: it reads ``cat.png``,
validates it is a PNG within the competition's size limits
(<=1024x1024 px, <=1 MiB), and writes the exact bytes to the entry
output path ``/output/entry.png`` (or the path given by the
ENTRY_OUTPUT / OUTPUT_DIR / MAKEFUN_OUTPUT_DIR environment variables).
No pixels are touched, so the output is byte-identical on every run.
"""

import os
import struct

ASSET_NAME = "cat.png"
OUTPUT_NAME = "entry.png"

MAX_DIMENSION = 1024
MAX_FILE_SIZE = 1048576  # 1 MiB

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def _asset_path() -> str:
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), ASSET_NAME)


def _output_path() -> str:
    entry_output = os.environ.get("ENTRY_OUTPUT")
    if entry_output:
        return entry_output
    for var in ("OUTPUT_DIR", "MAKEFUN_OUTPUT_DIR"):
        out_dir = os.environ.get(var)
        if out_dir:
            return os.path.join(out_dir, OUTPUT_NAME)
    return os.path.join(os.sep, "output", OUTPUT_NAME)


def _validate_png(data: bytes) -> None:
    if len(data) < 8 or data[:8] != PNG_SIGNATURE:
        raise ValueError("cat.png is not a PNG file (bad signature)")
    if len(data) > MAX_FILE_SIZE:
        raise ValueError(
            "cat.png exceeds 1 MiB: %d bytes" % len(data)
        )
    if len(data) < 33 or data[12:16] != b"IHDR":
        raise ValueError("cat.png has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise ValueError(
            "cat.png is %dx%d, over the 1024x1024 limit" % (width, height)
        )
    if len(data) < 12 or data[-12:] != b"\x00\x00\x00\x00IEND\xaeB`\x82":
        raise ValueError("cat.png does not end with a valid IEND chunk")


def main() -> None:
    with open(_asset_path(), "rb") as handle:
        data = handle.read()
    _validate_png(data)

    output = _output_path()
    out_dir = os.path.dirname(output)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(output, "wb") as handle:
        handle.write(data)
    os.chmod(output, 0o644)


if __name__ == "__main__":
    main()
