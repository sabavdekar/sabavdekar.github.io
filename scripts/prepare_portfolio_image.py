"""Convert a portfolio photo to WebP at a browser-friendly size using Pillow."""

import argparse
from pathlib import Path

from PIL import Image, ImageOps


def prepare_photo(source: Path, destination: Path) -> None:
    """Honor camera orientation and downsize without enlarging the original."""
    with Image.open(source) as original:
        photo = ImageOps.exif_transpose(original).convert("RGB")
    photo.thumbnail((1680, 1100), Image.Resampling.LANCZOS)
    destination.parent.mkdir(parents=True, exist_ok=True)
    photo.save(destination, "WEBP", quality=87, method=6)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    prepare_photo(args.source, args.destination)
