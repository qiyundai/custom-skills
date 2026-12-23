import sys, time
from pathlib import Path

PHOTOS = {".jpg", ".jpeg", ".png", ".heic", ".heif", ".gif", ".tif", ".tiff", ".cr2", ".nef", ".arw", ".dng"}
SIDECARS = {".xmp", ".aae"}


def main():
    root = Path(sys.argv[1])
    if not root.is_dir():
        sys.exit(f"Not a folder: {root}")
    for photo in sorted(p for p in root.iterdir() if p.is_file() and p.suffix.lower() in PHOTOS):
        t = time.localtime(photo.stat().st_mtime)
        dest = root / f"{t.tm_year:04}" / f"{t.tm_mon:02}"
        dest.mkdir(parents=True, exist_ok=True)
        group = [photo] + [p for p in root.iterdir() if p.stem == photo.stem and p.suffix.lower() in SIDECARS]
        stem, n = photo.stem, 1
        while any((dest / (stem + p.suffix)).exists() for p in group):
            stem, n = f"{photo.stem}_{n}", n + 1
        for p in group:
            p.rename(dest / (stem + p.suffix))


main()
