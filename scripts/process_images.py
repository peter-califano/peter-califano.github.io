#!/usr/bin/env python3
"""
Processes full-resolution artwork from originals/ into web-ready images.

For every image in originals/ that doesn't already have a matching entry
in artworks.json:
  - saves a ~2000px-long-edge WebP to images/<slug>.webp
  - saves a ~600px-long-edge WebP thumbnail to images/<slug>-thumb.webp
  - prompts for title/year/medium/size/description and adds the entry
    to artworks.json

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


def prompt(label, default=""):
    suffix = f" [{default}]" if default else ""
    answer = input(f"  {label}{suffix}: ").strip()
    return answer if answer else default


def prompt_for_details(src, suggested_title):
    print(f"\n{src.name}")
    title = prompt("Title", suggested_title)
    year = prompt("Year")
    medium = prompt("Medium")
    size = prompt("Size")
    description = prompt("Description")
    alt = prompt("Alt text (for accessibility)", title)
    return {
        "title": title,
        "year": year,
        "medium": medium,
        "size": size,
        "description": description,
        "alt": alt,
    }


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

    new_sources = [src for src in sources if slugify(src.stem) not in existing_ids]
    for src in sources:
        if slugify(src.stem) in existing_ids:
            print(f"skip {src.name} (slug '{slugify(src.stem)}' already in artworks.json)")

    if not new_sources:
        print("\nNo new images to add.")
        return

    print(f"\nFound {len(new_sources)} new image(s). Enter details for each "
          f"(press Enter to skip a field or accept the default).")

    added = 0
    for src in new_sources:
        slug = slugify(src.stem)
        details = prompt_for_details(src, title_from_filename(src.stem))

        with Image.open(src) as img:
            img = ImageOps.exif_transpose(img)
            img = img.convert("RGB")

            web_img = resize_to_long_edge(img, WEB_LONG_EDGE)
            web_path = IMAGES_DIR / f"{slug}.webp"
            web_img.save(web_path, "WEBP", quality=85)

            thumb_img = resize_to_long_edge(img, THUMB_LONG_EDGE)
            thumb_path = IMAGES_DIR / f"{slug}-thumb.webp"
            thumb_img.save(thumb_path, "WEBP", quality=80)

        artworks.append({
            "id": slug,
            "title": details["title"],
            "year": details["year"],
            "medium": details["medium"],
            "size": details["size"],
            "image": f"images/{slug}.webp",
            "thumb": f"images/{slug}-thumb.webp",
            "alt": details["alt"],
            "description": details["description"],
        })
        existing_ids.add(slug)
        added += 1
        print(f"  -> saved {slug}.webp + {slug}-thumb.webp")

    if added:
        ARTWORKS_JSON.write_text(json.dumps(artworks, indent=2) + "\n", encoding="utf-8")
        print(f"\nAdded {added} new entr{'y' if added == 1 else 'ies'} to artworks.json.")


if __name__ == "__main__":
    main()
