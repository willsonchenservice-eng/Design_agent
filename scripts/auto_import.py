#!/usr/bin/env python3
"""
Auto import ALL wutiao images from Downloads!
"""

import os
import sys
import shutil
from pathlib import Path
import hashlib

PROJECT_ROOT = Path(__file__).parent.parent
IMAGES_DIR = PROJECT_ROOT / "website" / "images"
IMAGES_DIR.mkdir(parents=True, exist_ok=True)

DOWNLOADS_DIR = Path.home() / "Downloads"

def get_file_hash(filepath):
    with open(filepath, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:12]

def auto_import():
    print("=" * 60)
    print("WUTIAO AUTO-IMPORTER")
    print("=" * 60)

    # Find all wutiao images
    print(f"\n📂 Scanning Downloads folder: {DOWNLOADS_DIR}")

    wutiao_files = []
    if DOWNLOADS_DIR.exists():
        for file in DOWNLOADS_DIR.iterdir():
            if file.is_file():
                ext = file.suffix.lower()
                if ext in ['.png', '.jpg', '.jpeg', '.webp', '.gif']:
                    if 'wutiao' in file.name.lower():
                        wutiao_files.append(file)

    # Sort by newest first
    wutiao_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)

    print(f"✅ Found {len(wutiao_files)} wutiao images!")

    # Import them all!
    imported = 0
    skipped = 0

    print(f"\n📥 Importing to: {IMAGES_DIR}")

    for i, file in enumerate(wutiao_files, 1):
        file_hash = get_file_hash(file)
        ext = file.suffix.lower()
        new_filename = f"wutiao_{file_hash}{ext}"
        dest_path = IMAGES_DIR / new_filename

        if not dest_path.exists():
            shutil.copy2(file, dest_path)
            print(f"  [{i}] ✅ Imported: {new_filename}")
            imported += 1
        else:
            print(f"  [{i}] ℹ️  Skipped (exists): {new_filename}")
            skipped += 1

    print("\n" + "=" * 60)
    print(f"\n✅ Done!")
    print(f"   Imported: {imported} new images")
    print(f"   Skipped: {skipped} (already existed)")

    # Show current images
    print(f"\n🖼️  All images in website/images/:")
    all_images = sorted([f for f in IMAGES_DIR.iterdir() if f.is_file()])
    for i, file in enumerate(all_images, 1):
        size_mb = file.stat().st_size / (1024 * 1024)
        print(f"   [{i}] {file.name} ({size_mb:.2f} MB)")

    print("\n" + "=" * 60)
    print(f"\n💡 Next steps:")
    print(f"   1. Edit website/script.js to add new images to gallery")
    print(f"   2. Refresh http://localhost:8000 to see!")

if __name__ == "__main__":
    auto_import()
