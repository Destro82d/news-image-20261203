#!/usr/bin/env python3
"""Entry program for news-image-20261203.

Copies the poster shipped beside this file (poster.png) to the output
directory as entry.png, after checking it is a well-formed PNG within
the contest limits (at most 1024x1024, at most 1 MiB). Standard
library only; runs with no network.
"""
import os
import shutil
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1048576
MAX_DIM = 1024


def png_dimensions(data):
    """Return (width, height) from the IHDR chunk, or None if absent."""
    if len(data) < 33 or not data.startswith(PNG_SIGNATURE):
        return None
    if data[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def png_is_whole(data):
    """Walk every chunk: each must fit, carry a correct CRC, end at IEND."""
    import binascii

    pos = len(PNG_SIGNATURE)
    saw_iend = False
    while pos + 12 <= len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        ctype = data[pos + 4:pos + 8]
        end = pos + 12 + length
        if end > len(data):
            return False
        (stored_crc,) = struct.unpack(">I", data[pos + 8 + length:end])
        if binascii.crc32(data[pos + 4:pos + 8 + length]) & 0xFFFFFFFF != stored_crc:
            return False
        pos = end
        if ctype == b"IEND":
            saw_iend = True
            break
    return saw_iend and pos == len(data)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "poster.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    dest = os.path.join(out_dir, "entry.png")

    with open(source, "rb") as fh:
        data = fh.read()

    if not data.startswith(PNG_SIGNATURE):
        print("FAIL: poster.png does not start with the PNG signature")
        return 1
    dims = png_dimensions(data)
    if dims is None:
        print("FAIL: poster.png has no readable IHDR chunk")
        return 1
    width, height = dims
    if width > MAX_DIM or height > MAX_DIM:
        print(f"FAIL: poster is {width}x{height}, over the {MAX_DIM} limit")
        return 1
    if len(data) > MAX_BYTES:
        print(f"FAIL: poster is {len(data)} bytes, over the {MAX_BYTES} limit")
        return 1
    if not png_is_whole(data):
        print("FAIL: poster.png is truncated or a chunk CRC does not match")
        return 1

    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(source, dest)
    print(f"OK: wrote {dest} ({len(data)} bytes, {width}x{height} PNG)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
