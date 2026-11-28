#!/usr/bin/env python3
"""Delivery program for the news-image-20261127 entry.

The picture itself is drawn at build time by draw.py (the drawing code is
part of this repository) and committed as entry.png. This entrypoint only
copies that finished page, byte for byte, to /output/entry.png, so two
runs always produce identical output. Standard library only, no network.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
DST = os.path.join(OUT_DIR, "entry.png")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    shutil.copyfile(SRC, DST)
    os.chmod(DST, 0o644)
    print(f"wrote {DST} ({os.path.getsize(DST)} bytes)")


if __name__ == "__main__":
    main()
