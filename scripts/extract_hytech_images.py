"""Export the selected HyTech figures from the FSAE Battery Design PDF as WebP.

Install PyMuPDF and Pillow, then run `python3 scripts/extract_hytech_images.py DECK.pdf`.
The source is the November 2026 interview deck. The xrefs are specific to that PDF.
"""

import argparse
from io import BytesIO
from pathlib import Path

import pymupdf
from PIL import Image, ImageChops


FIGURES = {
    "battery-module": (1, 17),
    "original-interconnect-stackup": (4, 56),
    "interconnect-assembly": (5, 90),
    "center-clamp-stackup": (6, 93),
    "cell-test-bench": (9, 125),
    "hppc-voltage-response": (9, 121),
    "inverter-original-cad": (10, 128),
    "inverter-repackaged": (10, 136),
    "inverter-lid-draft": (10, 129),
    "ht11-acceleration-sweep": (13, 151),
    "ht11-cell-heat": (14, 154),
    "ht11-pack-mass": (14, 155),
    "ht11-endurance-current": (15, 162),
    "ht11-module-mass-breakdown": (16, 179),
    "ht11-cell-discharge-curves": (16, 180),
}


def export_figures(deck_path: Path, output_dir: Path) -> None:
    """Save the original embedded figures at web-friendly resolutions."""
    with pymupdf.open(deck_path) as deck:
        for name, (slide, xref) in FIGURES.items():
            refs = {item["xref"] for item in deck[slide - 1].get_image_info(xrefs=True)}
            if xref not in refs:
                raise ValueError(f"Expected {name} (image {xref}) on slide {slide}")

        output_dir.mkdir(parents=True, exist_ok=True)
        for name, (_, xref) in FIGURES.items():
            source = deck.extract_image(xref)
            with Image.open(BytesIO(source["image"])) as embedded:
                image = embedded.convert("RGB")

            if source["smask"]:
                mask_source = deck.extract_image(source["smask"])
                with Image.open(BytesIO(mask_source["image"])) as mask:
                    background = Image.new("RGB", image.size, "white")
                    background.paste(image, mask=mask.convert("L"))
                    image = background

            if name == "battery-module":
                white = Image.new("RGB", image.size, "white")
                bounds = ImageChops.difference(image, white).convert("L")
                content = bounds.point(lambda level: 255 if level > 30 else 0).getbbox()
                if content:
                    left, top, right, bottom = content
                    image = image.crop((left - 14, top - 14, right + 14, bottom + 14))

            image.thumbnail((1440, 1080), Image.Resampling.LANCZOS)
            image.save(output_dir / f"{name}.webp", "WEBP", quality=88, method=6)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck", type=Path)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "assets" / "hytech",
    )
    args = parser.parse_args()
    export_figures(args.deck, args.output_dir)
