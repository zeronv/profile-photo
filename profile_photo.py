#!/usr/bin/env python3
"""Remove background from a photo and replace with white. For profile pics."""

import sys
import argparse
from pathlib import Path

try:
    from rembg import remove
except ImportError:
    print("Missing dependency. Run:  pip install rembg[cpu] pillow")
    sys.exit(1)

from PIL import Image

# Enable HEIC support
try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:
    pass


def make_profile_photo(input_path: str, output_path: str = None, size: int = None):
    """Remove background, replace with white, optionally resize."""
    inp = Path(input_path)
    if not inp.exists():
        print(f"File not found: {inp}")
        sys.exit(1)

    if output_path is None:
        output_path = str(inp.parent / f"{inp.stem}_profile.png")

    print(f"Processing {inp.name}...")

    # Remove background (returns RGBA with transparent background)
    with open(inp, "rb") as f:
        result = remove(f.read())

    # Load the transparent result
    fg = Image.open(__import__("io").BytesIO(result)).convert("RGBA")

    # Create white background, paste foreground onto it
    white_bg = Image.new("RGBA", fg.size, (255, 255, 255, 255))
    white_bg.paste(fg, mask=fg)
    final = white_bg.convert("RGB")

    # Optional: resize to square (pad with white, no cropping)
    if size:
        w, h = final.size
        side = max(w, h)
        square = Image.new("RGB", (side, side), (255, 255, 255))
        square.paste(final, ((side - w) // 2, (side - h) // 2))
        final = square.resize((size, size), Image.LANCZOS)

    final.save(output_path, quality=95)
    print(f"Saved to: {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Remove background, make white profile photo")
    parser.add_argument("input", help="Path to input image")
    parser.add_argument("-o", "--output", help="Output path (default: <name>_profile.png)")
    parser.add_argument("-s", "--size", type=int, help="Resize to square NxN pixels (e.g. 500)")
    args = parser.parse_args()

    make_profile_photo(args.input, args.output, args.size)
