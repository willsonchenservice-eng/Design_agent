#!/usr/bin/env python3
"""
Import manually saved images from wutiao.toolpai.com
"""

import os
import sys
import shutil
from pathlib import Path
from PIL import Image
import hashlib

PROJECT_ROOT = Path(__file__).parent.parent
IMAGES_DIR = PROJECT_ROOT / "website" / "images"
IMAGES_DIR.mkdir(parents=True, exist_ok=True)

DOWNLOADS_DIR = Path.home() / "Downloads"

def get_file_hash(filepath):
    """Generate a hash for file content to avoid duplicates"""
    with open(filepath, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]

def process_image(source_path):
    """Process and import a single image"""
    try:
        # Check if it's an image
        ext = source_path.suffix.lower()
        if ext not in ['.png', '.jpg', '.jpeg', '.webp', '.gif']:
            return None

        # Generate filename
        file_hash = get_file_hash(source_path)
        dest_filename = f"wutiao_{file_hash}{ext}"
        dest_path = IMAGES_DIR / dest_filename

        if dest_path.exists():
            print(f"  Already exists: {dest_filename}")
            return dest_filename

        # Copy file
        shutil.copy2(source_path, dest_path)
        print(f"  Imported: {dest_filename}")

        return dest_filename

    except Exception as e:
        print(f"  Failed to process {source_path.name}: {e}")
        return None

def scan_and_import():
    """Scan Downloads folder for images"""
    print("=" * 60)
    print("Wutiao Image Importer")
    print("=" * 60)

    # Look in Downloads folder
    print(f"\n📂 Scanning Downloads folder: {DOWNLOADS_DIR}")

    imported_filenames = []

    if DOWNLOADS_DIR.exists():
        # Get recent image files
        image_files = []
        for file in DOWNLOADS_DIR.iterdir():
            if file.is_file():
                ext = file.suffix.lower()
                if ext in ['.png', '.jpg', '.jpeg', '.webp', '.gif']:
                    image_files.append(file)

        # Sort by modification time (newest first)
        image_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)

        print(f"  Found {len(image_files)} image files in Downloads")

        if len(image_files) > 0:
            print("\n🔍 Recent images (newest first):")
            for i, file in enumerate(image_files[:20]):  # Show 20 most recent
                mtime = file.stat().st_mtime
                size_mb = file.stat().st_size / (1024 * 1024)
                print(f"  [{i+1}] {file.name} ({size_mb:.2f} MB)")

            print("\n" + "=" * 60)
            print("\n💡 How to use:")
            print("1. Open https://wutiao.toolpai.com/ in your browser")
            print("2. Right-click on any image you like -> Save Image As...")
            print("3. Save it to Downloads folder (default location)")
            print("4. Then run this script again to import them")
            print("\nOr, if you have images in Downloads folder already:")
            print("  - Move them to website/images/ folder manually")
            print("  - Or specify a folder with: python3 import_images.py /path/to/folder")

    print("\n" + "=" * 60)
    print(f"\n📁 Target folder for imported images:")
    print(f"  {IMAGES_DIR}")

    # Also check if there's a wutiao download folder
    wutiao_downloads = DOWNLOADS_DIR / "wutiao"
    if wutiao_downloads.exists():
        print(f"\n✅ Found wutiao folder in Downloads!")
        for file in wutiao_downloads.iterdir():
            if file.is_file():
                process_image(file)

    print("\n✅ Done!")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Import from specific folder
        folder = Path(sys.argv[1])
        if folder.exists() and folder.is_dir():
            print(f"Importing from folder: {folder}")
            for file in folder.iterdir():
                if file.is_file():
                    process_image(file)
        else:
            print(f"Folder not found: {folder}")
    else:
        scan_and_import()
