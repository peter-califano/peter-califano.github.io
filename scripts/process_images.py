#!/usr/bin/env python3
"""
Processes full-resolution artwork from originals/ into web-ready images.

For every image in originals/ that doesn't already have a matching entry
in artworks.json:
  - saves a ~2000px-long-edge WebP to images/<slug>.webp
  - saves a ~600px-long-edge WebP thumbnail to images/<slug>-thumb.webp
  - appends a stub entry to artworks.json for you to fill in

Usage:
    python scripts/process_images.py
"""

import json
import re
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
ORIGINALS_DIR = ROOT / "originals"
IMAGES_DIR = ROOT / "images"
ARTWORKS_JSON = ROOT / "artworks.json"

WEB_LONG_EDGE = 2000
THUMB_LONG_EDGE = 600
VALID_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp"}


def slugify(name):
    slug = name.lower()
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    return slug.strip("-")


def resize_to_long_edge(img, long_edge):
    width, height = img.size
    if width >= height:
        new_width = long_edge
        new_height = round(height * (long_edge / width))
    else:
        new_height = long_edge
        new_width = round(width * (long_edge / height))
    if new_width >= width and new_height >= height:
        return img.copy()
    return img.resize((new_width, new_height), Image.LANCZOS)


def title_from_filename(stem):
    words = re.split(r"[-_]+", stem)
    return " ".join(w.capitalize() for w in words if w)


def main():
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    ORIGINALS_DIR.mkdir(parents=True, exist_ok=True)

    artworks = []
    if ARTWORKS_JSON.exists():
        artworks = json.loads(ARTWORKS_JSON.read_text(encoding="utf-8"))
    existing_ids = {a["id"] for a in artworks}

    sources = sorted(
        p for p in ORIGINALS_DIR.iterdir()
        if p.is_file() and p.suffix.lower() in VALID_EXTENSIONS
    )

    if not sources:
        print("No images found in originals/. Drop files there and re-run.")
        return

    added = 0
    for src in sources:
        slug = slugify(src.stem)
        if slug in existing_ids:
            print(f"skip {src.name} (slug '{slug}' already in artworks.json)")
            continue

        with Image.open(src) as img:
            img = ImageOps.exif_transpose(img)
            img = img.convert("RGB")

            web_img = resize_to_long_edge(img, WEB_LONG_EDGE)
            web_path = IMAGES_DIR / f"{slug}.webp"
            web_img.save(web_path, "WEBP", quality=85)

            thumb_img = resize_to_long_edge(img, THUMB_LONG_EDGE)
            thumb_path = IMAGES_DIR / f"{slug}-thumb.webp"
            thumb_img.save(thumb_path, "WEBP", quality=80)

        title = title_from_filename(src.stem)
        artworks.append({
            "id": slug,
            "title": title,
            "year": "",
            "medium": "",
            "size": "",
            "image": f"images/{slug}.webp",
            "thumb": f"images/{slug}-thumb.webp",
            "alt": title,
            "description": "",
        })
        existing_ids.add(slug)
        added += 1
        print(f"processed {src.name} -> {slug}.webp + {slug}-thumb.webp")

    if added:
        ARTWORKS_JSON.write_text(json.dumps(artworks, indent=2) + "\n", encoding="utf-8")
        print(f"\nAdded {added} new entr{'y' if added == 1 else 'ies'} to artworks.json.")
        print("Edit the new entries to fill in year, medium, size, and description.")
    else:
        print("\nNo new images to add.")


if __name__ == "__main__":
    main()
