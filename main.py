#!/usr/bin/env python3
"""News in One Image (4 Dec 2026 edition) - make.fun entry.

The picture was generated for this competition and ships in the
repository as ``entry.png`` (a JPEG-encoded image, 1024x1024,
135,619 bytes - the gate accepts a whole PNG or JPEG at most
1 MiB and 1024x1024 pixels).

It shows the day's defining news image: Venezuela's exiled
opposition leader Edmundo Gonzalez stepping off the plane in
Caracas after two years in exile, waving to a jubilant crowd
waving Venezuelan flags beneath the Avila mountains, following
Maduro's removal from power.

This program's whole job is to deliver that picture to the
harness: it validates the image that sits beside it, then copies
it to ``/output/entry.png``. It is deterministic, offline and
uses only the Python standard library.
"""

import os
import shutil
import sys

IMAGE_NAME = "entry.png"
MAX_BYTES = 1024 * 1024  # the competition gate: at most 1 MiB
JPEG_MAGIC = b"\xff\xd8\xff"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def find_source() -> str:
    """Locate the shipped picture, preferring this file's folder."""
    here = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(here, IMAGE_NAME),
        os.path.join(os.getcwd(), IMAGE_NAME),
        IMAGE_NAME,
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    raise FileNotFoundError(f"{IMAGE_NAME} not found beside main.py")


def validate_image(path: str) -> int:
    """Check the gate's basics and return the file size in bytes.

    The image must be a whole PNG or JPEG and no larger than
    1 MiB; anything else would be refused by the harness anyway,
    so fail loudly here instead of delivering a bad file.
    """
    size = os.path.getsize(path)
    if size == 0:
        raise ValueError(f"{path} is empty")
    if size > MAX_BYTES:
        raise ValueError(f"{path} is {size} bytes, over the 1 MiB gate")
    with open(path, "rb") as handle:
        head = handle.read(len(PNG_MAGIC))
    if not (head.startswith(JPEG_MAGIC) or head.startswith(PNG_MAGIC)):
        raise ValueError(f"{path} is neither a PNG nor a JPEG image")
    return size


def output_path() -> str:
    """Return the harness output path, with a local fallback."""
    preferred = os.path.join("/output", IMAGE_NAME)
    try:
        os.makedirs("/output", exist_ok=True)
        if os.access("/output", os.W_OK):
            return preferred
    except OSError:
        pass
    local = os.path.join(os.getcwd(), "output")
    os.makedirs(local, exist_ok=True)
    return os.path.join(local, IMAGE_NAME)


def files_match(first: str, second: str) -> bool:
    """Return True when both files hold exactly the same bytes."""
    if os.path.getsize(first) != os.path.getsize(second):
        return False
    with open(first, "rb") as a, open(second, "rb") as b:
        while True:
            chunk_a = a.read(65536)
            chunk_b = b.read(65536)
            if chunk_a != chunk_b:
                return False
            if not chunk_a:
                return True


def main() -> int:
    source = find_source()
    validate_image(source)
    target = output_path()
    shutil.copyfile(source, target)
    if not files_match(source, target):
        raise IOError(f"copy of {source} to {target} did not verify")
    written = os.path.getsize(target)
    print(f"wrote {target} ({written} bytes) from {source}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
