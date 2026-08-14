#!/usr/bin/env python3
"""Compress every image in a folder to a chosen size limit."""

import argparse
import io
import shutil
from pathlib import Path

from PIL import Image, ImageOps


EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}


def save_to_bytes(image, format_name, quality=95):
    """Encode an image in memory and return its bytes."""
    output = io.BytesIO()

    if format_name == "JPEG":
        if "A" in image.getbands():
            background = Image.new("RGB", image.size, "white")
            background.paste(image, mask=image.getchannel("A"))
            image = background
        elif image.mode not in ("RGB", "L"):
            image = image.convert("RGB")
        image.save(output, "JPEG", quality=quality, optimize=True, progressive=True)
    elif format_name == "WEBP":
        image.save(output, "WEBP", quality=quality, method=6)
    else:
        image.save(output, "PNG", optimize=True)

    return output.getvalue()


def compress(source, destination, limit):
    """Compress one image and return (old size, new size, final path)."""
    old_size = source.stat().st_size
    destination.parent.mkdir(parents=True, exist_ok=True)

    if old_size <= limit:
        shutil.copy2(source, destination)
        return old_size, old_size, destination

    with Image.open(source) as opened:
        image = ImageOps.exif_transpose(opened)
        image.load()

    suffix = source.suffix.lower()
    format_name = "PNG" if suffix == ".png" else "WEBP" if suffix == ".webp" else "JPEG"

    if format_name == "JPEG" and destination.suffix.lower() not in {".jpg", ".jpeg"}:
        destination = destination.with_name(destination.name + ".jpg")

    while True:
        qualities = (95,) if format_name == "PNG" else range(95, 14, -5)

        for quality in qualities:
            data = save_to_bytes(image, format_name, quality)
            if len(data) <= limit:
                destination.write_bytes(data)
                return old_size, len(data), destination

        new_size = (max(1, int(image.width * 0.9)), max(1, int(image.height * 0.9)))
        if new_size == image.size:
            raise RuntimeError("Could not reach the requested file size")
        image = image.resize(new_size, Image.Resampling.LANCZOS)


def main():
    parser = argparse.ArgumentParser(description="Compress all images in a folder.")
    parser.add_argument("folder", type=Path, help="Folder containing images")
    parser.add_argument("-o", "--output", type=Path, help="Output folder")
    parser.add_argument("--max-mb", type=float, default=0.99, help="Maximum size in MB (default: 0.99)")
    parser.add_argument("-r", "--recursive", action="store_true", help="Include subfolders")
    args = parser.parse_args()

    folder = args.folder.resolve()
    output = (args.output or folder / "compressed").resolve()
    if not folder.is_dir() or args.max_mb <= 0:
        parser.error("Use an existing folder and a positive --max-mb value")

    pattern = "**/*" if args.recursive else "*"
    images = [
        path for path in folder.glob(pattern)
        if path.is_file()
        and path.suffix.lower() in EXTENSIONS
        and output not in path.resolve().parents
    ]

    limit = int(args.max_mb * 1_000_000)
    failed = 0
    for source in images:
        try:
            old, new, saved = compress(source, output / source.relative_to(folder), limit)
            print(f"OK   {source.name}: {old / 1_000_000:.2f} -> {new / 1_000_000:.2f} MB  ({saved})")
        except Exception as error:
            failed += 1
            print(f"FAIL {source.name}: {error}")

    print(f"Done: {len(images) - failed}/{len(images)} images")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
