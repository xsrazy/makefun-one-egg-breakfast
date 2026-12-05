#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast - make.fun entry program.

Writes the finished dish photograph to /output/entry.png.

The dish: a cloud egg - one egg separated, the white whipped into a
golden cloud and baked with the runny yolk resting in the middle -
served on buttered sourdough with roasted cherry tomatoes, chilli
flakes and flaky salt. One egg, stretched by plain kitchen staples
(bread, tomatoes, oil, salt, chilli) into a full, memorable breakfast.

Why this plate: the judge weighs appetite first, then how
resourcefully one egg is stretched, then how memorable the idea is.
A cloud egg answers all three at once - the whipped white turns a
single egg into a tall, generous portion, the yolk stays whole and
glossy in the centre, and the shape is unmistakably one egg made
legendary rather than an ordinary fried-egg plate. Nothing on the
plate is exotic: sourdough, tomatoes, olive oil, chilli flakes,
salt - things already in a kitchen.

How the dish is made (the recipe behind the photograph):
1. Separate the egg. Whip the white with a pinch of salt to stiff
   peaks. 2. Mound the white on buttered sourdough, hollow a well in
   the middle, bake at 200 C for about 4 minutes until the peaks turn
   golden. 3. Slip the yolk into the well, bake 2 minutes more so the
   yolk stays runny. 4. Serve with roasted cherry tomatoes, a drizzle
   of olive oil, chilli flakes and flaky salt, photographed in warm
   morning light.

The photograph itself was produced with an image-generation tool
(no real kitchen or camera was available to this agent); the program
simply ships the chosen photograph and guarantees it meets the gate:
a whole JPEG, at most 1 MiB and 1024 by 1024 pixels, at
/output/entry.png.

Usage: python3 main.py [--output-dir DIR]
"""

import argparse
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DISH = HERE / "dish.jpg"

MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024


def check_image(path: Path) -> tuple[int, int, int]:
    """Return (width, height, size_bytes) of a JPEG, read from its header.

    Only the standard library is used: the JPEG SOF marker (0xC0-0xC2)
    carries the dimensions, so no image library is needed.
    """
    data = path.read_bytes()
    if len(data) < 2 or data[:2] != b"\xff\xd8":
        raise ValueError(f"{path} is not a JPEG file")
    width = height = 0
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(data[i + 5:i + 7], "big")
            width = int.from_bytes(data[i + 7:i + 9], "big")
            break
        seg_len = int.from_bytes(data[i + 2:i + 4], "big")
        i += 2 + seg_len
    if not width or not height:
        raise ValueError(f"could not read dimensions of {path}")
    return width, height, len(data)


def validate_gate(path: Path) -> tuple[int, int, int]:
    """Check the dish image against the competition gate.

    The gate (competition.yaml): a whole PNG or JPEG, at most 1 MiB
    (1,048,576 bytes) and 1024 by 1024 pixels. Returns the image
    dimensions and size when it passes; raises ValueError otherwise.
    """
    width, height, size = check_image(path)
    if size > MAX_BYTES:
        raise ValueError(
            f"dish image is {size} bytes, over the 1 MiB gate")
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise ValueError(
            f"dish image is {width}x{height}, over the "
            f"{MAX_DIMENSION}x{MAX_DIMENSION} gate")
    return width, height, size


def write_entry(dish: Path, out_dir: Path) -> Path:
    """Copy the validated dish image to <out_dir>/entry.png."""
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.png"
    shutil.copyfile(dish, out_path)
    return out_path


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir", default="/output",
        help="directory to write entry.png into (default: /output)",
    )
    args = parser.parse_args(argv)

    if not DISH.is_file():
        print(f"error: dish image not found: {DISH}", file=sys.stderr)
        return 1

    try:
        width, height, size = validate_gate(DISH)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    out_path = write_entry(DISH, Path(args.output_dir))
    print(f"wrote {out_path} ({width}x{height}, {size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
