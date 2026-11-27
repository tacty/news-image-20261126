#!/usr/bin/env python3
"""make.fun entry — "Sum up 26 November's world news in one image".

The entry ships a single front-page image (image.png, 1024x1024, drawn
in the winner-template broadsheet style: date masthead, red subline,
region chips, UTC timeline, "The Day in Numbers", 13 numbered cards,
an ALSO column, a dotted world map with pins, and a DATE CHECK footer).
This program only verifies the bundled image against the gate limits
and copies it to /output/entry.png. No network, no randomness, no
clock: every run writes exactly the same bytes.

26 November 2026 in brief: Thanksgiving storms cut power to 800,000
homes and businesses across the US, a tanker blast in Cairo kills 31,
an Iranian drone strike in Kuwait kills two Italian technicians,
Guinea-Bissau's junta delays elections to 2028, and Milan come from
2-0 down to beat Olympiacos 4-2.
"""

import filecmp
import os
import shutil
import struct
import sys
from pathlib import Path

# Gate limits from the competition rules.
MAX_BYTES = 1_048_576
MAX_DIM = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def fail(message):
    """Abort with a message on stderr and a non-zero exit."""
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def check_png(path):
    """Refuse anything the gate would reject."""
    data = path.read_bytes()
    if data[:8] != PNG_MAGIC:
        fail(f"not a PNG file: {path}")
    if len(data) > MAX_BYTES:
        fail(f"image over 1 MiB: {len(data)} bytes")
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_DIM or height > MAX_DIM:
        fail(f"image over 1024x1024: {width}x{height}")
    return len(data)


def find_image(here):
    """The bundled front page: image.png, or the repo's only PNG."""
    candidate = here / "image.png"
    if candidate.is_file():
        return candidate
    pngs = sorted(here.glob("*.png"))
    if len(pngs) == 1:
        return pngs[0]
    fail(f"bundled image not found in {here}")


def main():
    here = Path(__file__).resolve().parent
    src = find_image(here)
    size = check_png(src)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / "entry.png"
    shutil.copyfile(src, dst)
    if not filecmp.cmp(src, dst, shallow=False):
        fail("written file does not match the bundled image")
    print(f"wrote {dst} ({size} bytes)")


if __name__ == "__main__":
    main()
