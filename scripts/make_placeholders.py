#!/usr/bin/env python3
"""One-off dev tool: generates placeholder gradient artworks so the gallery
layout can be previewed before real artwork is added. Not part of the
ongoing add-artwork workflow (see process_images.py for that)."""

import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
IMAGES_DIR = ROOT / "images"
ARTWORKS_JSON = ROOT / "artworks.json"

# (slug, title, medium, long_edge_px, short_edge_px, orientation, color_a, color_b)
PLACEHOLDERS = [
    ("placeholder-01", "Quiet Field", "Oil on canvas", 2000, 1500, "landscape", (235, 223, 206), (120, 140, 120)),
    ("placeholder-02", "Standing Figure", "Graphite on paper", 2000, 1400, "portrait", (40, 44, 58), (180, 150, 120)),
    ("placeholder-03", "Harbor Light", "Watercolor", 2000, 1600, "landscape", (200, 220, 230), (60, 90, 110)),
    ("placeholder-04", "Study in Red", "Oil on panel", 2000, 1500, "portrait", (120, 40, 40), (230, 200, 180)),
    ("placeholder-05", "Interior", "Acrylic on canvas", 1800, 1800, "square", (210, 200, 190), (90, 70, 60)),
]


def make_gradient(size, color_a, color_b, orientation):
    width, height = size
    img = Image.new("RGB", size)
    pixels = img.load()
    for y in range(height):
        for x in range(width):
            if orientation == "landscape":
                t = x / max(width - 1, 1)
            else:
                t = y / max(height - 1, 1)
            r = int(color_a[0] + (color_b[0] - color_a[0]) * t)
            g = int(color_a[1] + (color_b[1] - color_a[1]) * t)
            b = int(color_a[2] + (color_b[2] - color_a[2]) * t)
            pixels[x, y] = (r, g, b)
    return img


def main():
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    artworks = []
    if ARTWORKS_JSON.exists():
        existing = json.loads(ARTWORKS_JSON.read_text(encoding="utf-8"))
        existing_ids = {a["id"] for a in existing}
        artworks = existing
    else:
        existing_ids = set()

    for slug, title, medium, long_edge, short_edge, orientation, color_a, color_b in PLACEHOLDERS:
        if slug in existing_ids:
            print(f"skip {slug} (already in artworks.json)")
            continue

        if orientation == "landscape":
            full_size = (long_edge, short_edge)
            thumb_size = (600, int(600 * short_edge / long_edge))
        elif orientation == "portrait":
            full_size = (short_edge, long_edge)
            thumb_size = (int(600 * short_edge / long_edge), 600)
        else:
            full_size = (long_edge, long_edge)
            thumb_size = (600, 600)

        full_img = make_gradient(full_size, color_a, color_b, orientation)
        full_path = IMAGES_DIR / f"{slug}.webp"
        full_img.save(full_path, "WEBP", quality=82)

        thumb_img = make_gradient(thumb_size, color_a, color_b, orientation)
        thumb_path = IMAGES_DIR / f"{slug}-thumb.webp"
        thumb_img.save(thumb_path, "WEBP", quality=80)

        artworks.append({
            "id": slug,
            "title": title,
            "year": "2024",
            "medium": medium,
            "size": "24 x 30 in",
            "image": f"images/{slug}.webp",
            "thumb": f"images/{slug}-thumb.webp",
            "alt": f"{title}, a placeholder {medium.lower()} artwork",
            "description": "Placeholder artwork — replace with a real piece.",
        })
        print(f"created {slug}")

    ARTWORKS_JSON.write_text(json.dumps(artworks, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {ARTWORKS_JSON}")


if __name__ == "__main__":
    main()
