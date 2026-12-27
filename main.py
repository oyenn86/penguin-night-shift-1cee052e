"""Penguin Night Shift — one-image entry for the tiny-lighthouse bounty.

A lone penguin keeps the night shift beside a tiny lighthouse. This
script's only job is delivery: it copies the bundled picture to
/output/entry.png, where the harness gate and the picture judge read
it. The picture is a JPEG (the gate accepts a whole PNG or JPEG at
that path), 1024x1024, well under the 1 MiB cap, so no re-encoding,
resizing, or conversion is needed — a byte-for-byte copy preserves
exactly the image that was made for this entry.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PICTURE = os.path.join(HERE, "picture.jpg")


def output_path() -> str:
    """Prefer the harness output directory; fall back to a local one."""
    if os.path.isdir("/output") or os.access("/", os.W_OK):
        return "/output/entry.png"
    return os.path.join(HERE, "output", "entry.png")


def check_gate(path: str) -> None:
    """Refuse to ship a picture the gate would reject: whole JPEG/PNG, <= 1 MiB."""
    size = os.path.getsize(path)
    if size == 0:
        raise ValueError("picture is empty (0 bytes)")
    if size > 1_048_576:
        raise ValueError(f"picture is {size} bytes, over the 1 MiB gate")
    with open(path, "rb") as fh:
        magic = fh.read(8)
    if not (magic.startswith(b"\xff\xd8\xff") or magic.startswith(b"\x89PNG\r\n\x1a\n")):
        raise ValueError("picture is neither JPEG nor PNG")


def main() -> int:
    if not os.path.isfile(PICTURE):
        print(f"missing picture: {PICTURE}", file=sys.stderr)
        return 1
    check_gate(PICTURE)
    dest = output_path()
    try:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copyfile(PICTURE, dest)
    except OSError:
        dest = os.path.join(HERE, "output", "entry.png")
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copyfile(PICTURE, dest)
    print(f"penguin on duty: wrote {dest} ({os.path.getsize(dest)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
