"""Regenerate the conservative nearest-neighbor grid using Python's standard library."""

import argparse
import itertools
import re
import struct
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
STEP = 1 / 24
EPSILON = 1e-12


def lab(rgb):
    """Björn Ottosson's sRGB to Oklab transform. Keep in sync with src/oklab.pion."""
    r, g, b = (c / 255 for c in bytes.fromhex(rgb))
    r, g, b = (v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
               for v in (r, g, b))
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def read_palette():
    header, *rows = (SRC / "colors.csv").read_text(encoding="utf-8").splitlines()
    if header != "hex,en,zh_hans,zh_hant,aliases":
        raise ValueError("Unexpected CSV header")
    points = {}
    names = {}
    for line, row in enumerate(rows, 2):
        rgb, en, hans, hant, aliases = row.split(",")
        if not re.fullmatch("[A-F0-9]{6}", rgb) or rgb in points:
            raise ValueError(f"Line {line} has a duplicate or invalid RGB value")
        points[rgb] = lab(rgb)
        for term in [en, hans, hant] + (aliases.split("|") if aliases else []):
            if not term or term.strip() != term or '"' in term:
                raise ValueError(f"Invalid name on line {line}")
            key = re.sub(r"[ \t\r\n_-]", "", term.lower()).replace("grey", "gray")
            if key.endswith("色") and len(key) > 1:
                key = key[:-1]
            if not key or names.setdefault(key, rgb) != rgb:
                raise ValueError(f"Line {line} has an ambiguous name {term!r}")
    if not points:
        raise ValueError("Empty palette")
    return list(points.values())


def candidates(points, center):
    """Keep a point unless the center's winner beats it throughout the cell."""
    l, a, b = center
    distances = [(l - x)**2 + (a - y)**2 + (b - z)**2 for x, y, z in points]
    best = min(range(len(points)), key=distances.__getitem__)
    p, q, r = points[best]
    # The difference of squared distances is affine. This is its maximum
    # variation from the center to any corner, with slack for libm rounding.
    for i, (x, y, z) in enumerate(points):
        bound = STEP * (abs(x - p) + abs(y - q) + abs(z - r))
        if distances[i] - distances[best] <= bound + EPSILON:
            yield i


def generate(points):
    ids = []
    offsets = [0]
    for cell in itertools.product(range(24), range(-8, 8), range(-8, 8)):
        center = tuple((i + 0.5) * STEP for i in cell)
        ids.extend(candidates(points, center))
        offsets.append(len(ids))
    if len(ids) > 65535:
        raise ValueError("Candidate offsets exceed 16 bits")
    print(f"{len(points)} colors, {len(offsets) - 1} cells, {len(ids)} candidate IDs")
    return struct.pack(f"<{len(offsets) + len(ids)}H", *offsets, *ids)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    grid = SRC / "grid.bin"
    data = generate(read_palette())
    if args.check:
        if not grid.is_file() or grid.read_bytes() != data:
            raise SystemExit("Index out of date. Run python3 tools/index.py")
    else:
        grid.write_bytes(data)
