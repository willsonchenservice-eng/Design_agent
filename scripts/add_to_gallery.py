#!/usr/bin/env python3
"""
Add new images to the gallery easily
"""

import os
import sys
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
WEBSITE_DIR = PROJECT_ROOT / "website"
IMAGES_DIR = WEBSITE_DIR / "images"

GALLERY_ITEMS = [
    {
        "id": 13,
        "title": "AI Dashboard Design",
        "category": "ai",
        "image": "images/ai_dashboard_01.jpg",
        "source": "AI Artist",
        "isAI": True
    },
    {
        "id": 1,
        "title": "Account Menu - Left or Right",
        "category": "ui",
        "image": "images/017.png",
        "source": "Dribbble"
    },
    {
        "id": 2,
        "title": "Crypto Dashboard Design",
        "category": "ui",
        "image": "images/032.png",
        "source": "Dribbble"
    },
    {
        "id": 3,
        "title": "E-commerce Product Page",
        "category": "web",
        "image": "images/013.jpg",
        "source": "Inspiration"
    },
    {
        "id": 4,
        "title": "Floe Personalization",
        "category": "ui",
        "image": "images/012.png",
        "source": "Product"
    },
    {
        "id": 5,
        "title": "AI Platform Landing",
        "category": "web",
        "image": "images/026.png",
        "source": "Product"
    },
    {
        "id": 6,
        "title": "Meituan Logo",
        "category": "logo",
        "image": "images/020.png",
        "source": "Brand"
    },
    {
        "id": 7,
        "title": "SERES Logo",
        "category": "logo",
        "image": "images/025.png",
        "source": "Brand"
    },
    {
        "id": 8,
        "title": "Haoyecai Logo",
        "category": "logo",
        "image": "images/003.webp",
        "source": "Brand"
    },
    {
        "id": 9,
        "title": "Design Gallery",
        "category": "web",
        "image": "images/031.png",
        "source": "Inspiration"
    },
    {
        "id": 10,
        "title": "Pinterest Modal",
        "category": "ui",
        "image": "images/004.png",
        "source": "Product"
    },
    {
        "id": 11,
        "title": "Feishu Logo",
        "category": "logo",
        "image": "images/001.png",
        "source": "Brand"
    },
    {
        "id": 12,
        "title": "AI Platform Page 2",
        "category": "web",
        "image": "images/028.png",
        "source": "Product"
    }
]

def scan_for_new_images():
    """Scan images folder for new images to add"""
    print("=" * 60)
    print("Gallery Image Scanner")
    print("=" * 60)

    # Get existing images from gallery
    existing_images = set()
    for item in GALLERY_ITEMS:
        if item.get("image"):
            filename = Path(item["image"]).name
            existing_images.add(filename)

    # Scan images folder
    print(f"\n📂 Scanning: {IMAGES_DIR}")
    new_images = []
    if IMAGES_DIR.exists():
        for file in IMAGES_DIR.iterdir():
            if file.is_file():
                ext = file.suffix.lower()
                if ext in ['.png', '.jpg', '.jpeg', '.webp', '.gif']:
                    if file.name not in existing_images:
                        new_images.append(file)

    print(f"\n📊 Found {len(new_images)} new images in images folder")

    if new_images:
        print("\n✨ New images to add:")
        for i, file in enumerate(new_images):
            print(f"  [{i+1}] {file.name}")

        print("\n" + "=" * 60)
        print("\n💡 To add new images to gallery:")
        print("1. Save images to website/images/ folder")
        print("2. Edit website/script.js and add them to galleryItems array")
        print("3. Or use this script to auto-generate gallery data")
        print("\n📝 Current gallery data:")
        print(json.dumps(GALLERY_ITEMS, ensure_ascii=False, indent=4))
    else:
        print("\n✅ No new images found!")
        print("\n💡 How to add images:")
        print("1. Open https://wutiao.toolpai.com/ in your browser")
        print("2. Right-click and save any images you like")
        print("3. Save them to website/images/ folder")
        print("4. Then run this script again!")

    print("\n" + "=" * 60)

if __name__ == "__main__":
    scan_for_new_images()
