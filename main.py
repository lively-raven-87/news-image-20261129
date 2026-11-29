#!/usr/bin/env python3
"""Validate entry.png and copy it to the output directory.

Stdlib only. Reads entry.png next to this script, checks the PNG
signature, every chunk CRC and the IHDR dimensions (1024x1024),
copies it to $MAKEFUN_OUTPUT_DIR/entry.png (default ./out/entry.png),
then re-validates the copy. Deterministic: the copy is byte-identical
to the source, so repeated runs give identical output.
"""
import hashlib
import os
import struct
import sys
import zlib

EXPECTED_W = 1024
EXPECTED_H = 1024
PNG_SIG = b"\x89PNG\r\n\x1a\n"


def fail(msg):
    print("error: " + msg, file=sys.stderr)
    sys.exit(1)


def check_png(path):
    with open(path, "rb") as fh:
        data = fh.read()
    if len(data) < 8 or data[:8] != PNG_SIG:
        fail(path + ": bad PNG signature")
    pos = 8
    seen_ihdr = False
    seen_iend = False
    while pos < len(data):
        if pos + 8 > len(data):
            fail(path + ": truncated chunk header at offset %d" % pos)
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        end = pos + 12 + length
        if end > len(data):
            fail(path + ": truncated chunk %r" % ctype)
        body = data[pos + 8:pos + 8 + length]
        stored = struct.unpack(">I", data[pos + 8 + length:end])[0]
        actual = zlib.crc32(ctype + body) & 0xFFFFFFFF
        if actual != stored:
            fail(path + ": CRC mismatch in chunk %r" % ctype)
        if ctype == b"IHDR":
            if seen_ihdr:
                fail(path + ": duplicate IHDR")
            seen_ihdr = True
            if length != 13:
                fail(path + ": bad IHDR length")
            w, h = struct.unpack(">II", body[:8])
            if (w, h) != (EXPECTED_W, EXPECTED_H):
                fail(path + ": dimensions %dx%d, expected %dx%d"
                     % (w, h, EXPECTED_W, EXPECTED_H))
        if ctype == b"IEND":
            seen_iend = True
            if pos + 12 + length != len(data):
                fail(path + ": trailing data after IEND")
        pos = end
    if not seen_ihdr:
        fail(path + ": missing IHDR")
    if not seen_iend:
        fail(path + ": missing IEND")
    return data


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        fail("entry.png not found next to main.py: " + src)
    data = check_png(src)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(".", "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    with open(dst, "wb") as fh:
        fh.write(data)
    check_png(dst)
    digest = hashlib.sha256(data).hexdigest()
    print("ok: %s (%d bytes, sha256 %s)" % (dst, len(data), digest))


if __name__ == "__main__":
    main()
