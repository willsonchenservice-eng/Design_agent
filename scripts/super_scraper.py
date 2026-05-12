#!/usr/bin/env python3
"""
Super scraper - no extra dependencies needed!
"""

import os
import sys
import time
import json
import hashlib
import re
from pathlib import Path
from urllib.parse import urljoin, urlparse
import requests

PROJECT_ROOT = Path(__file__).parent.parent
IMAGES_DIR = PROJECT_ROOT / "website" / "images"
IMAGES_DIR.mkdir(parents=True, exist_ok=True)

DOWNLOAD_DIR = PROJECT_ROOT / "downloaded_images"
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9,zh-CN;q=0.8,zh;q=0.7",
    "Referer": "https://wutiao.toolpai.com/"
}

def get_file_hash(content):
    return hashlib.sha256(content).hexdigest()[:12]

def download_image(url, save_dir, index):
    try:
        print(f"  Downloading [{index}]: {url[:70]}...")
        response = requests.get(url, headers=HEADERS, timeout=30)
        response.raise_for_status()

        content = response.content
        file_hash = get_file_hash(content)

        content_type = response.headers.get('content-type', '')
        if 'png' in content_type:
            ext = 'png'
        elif 'jpg' in content_type or 'jpeg' in content_type:
            ext = 'jpg'
        elif 'webp' in content_type:
            ext = 'webp'
        elif 'gif' in content_type:
            ext = 'gif'
        else:
            parsed = urlparse(url)
            path = parsed.path.lower()
            if path.endswith('.png'):
                ext = 'png'
            elif path.endswith('.jpg') or path.endswith('.jpeg'):
                ext = 'jpg'
            elif path.endswith('.webp'):
                ext = 'webp'
            elif path.endswith('.gif'):
                ext = 'gif'
            else:
                ext = 'jpg'

        filename = f"wutiao_{file_hash}.{ext}"
        filepath = save_dir / filename

        if not filepath.exists():
            with open(filepath, 'wb') as f:
                f.write(content)
            print(f"    ✅ Saved: {filename}")
            return True, filename
        else:
            print(f"    ℹ️  Already exists")
            return True, filename

    except Exception as e:
        print(f"    ❌ Failed: {e}")
        return False, None

def extract_urls_from_content(content):
    """Extract URLs from content using regex"""
    all_urls = set()

    # Pattern 1: Full image URLs
    pattern1 = r'https?://[^\s<>\"]+\.(?:png|jpg|jpeg|webp|gif)'
    matches1 = re.findall(pattern1, content, re.IGNORECASE)
    for m in matches1:
        all_urls.add(m)

    # Pattern 2: URLs that look like images
    pattern2 = r'https?://[^\s<>\"]*?(?:image|img|photo|screenshot|cdn|upload|assets)[^\s<>\"]*'
    matches2 = re.findall(pattern2, content, re.IGNORECASE)
    for m in matches2:
        all_urls.add(m)

    # Pattern 3: src attributes
    pattern3 = r'src\s*=\s*["\']([^"\']+)["\']'
    matches3 = re.findall(pattern3, content)
    for m in matches3:
        if m.startswith('//'):
            m = 'https:' + m
        elif m.startswith('/'):
            m = urljoin('https://wutiao.toolpai.com/', m)
        if m:
            all_urls.add(m)

    # Pattern 4: data-src or other attributes
    pattern4 = r'data-(?:src|srcset|original)\s*=\s*["\']([^"\']+)["\']'
    matches4 = re.findall(pattern4, content)
    for m in matches4:
        for part in m.split(','):
            part = part.strip()
            if part.startswith('//'):
                part = 'https:' + part
            elif part.startswith('/'):
                part = urljoin('https://wutiao.toolpai.com/', part)
            if part:
                all_urls.add(part)

    return list(all_urls)

def scrape_and_download():
    print("=" * 60)
    print("Wutiao Super Scraper")
    print("=" * 60)

    urls_to_try = [
        "https://wutiao.toolpai.com/",
    ]

    session = requests.Session()
    session.headers.update(HEADERS)

    all_found_urls = set()

    for url in urls_to_try:
        print(f"\n🔍 Fetching: {url}")
        try:
            response = session.get(url, timeout=30)
            print(f"  Status: {response.status_code}")

            if response.status_code == 200:
                content = response.text
                urls = extract_urls_from_content(content)
                print(f"  Found {len(urls)} URLs in this page")
                for u in urls:
                    all_found_urls.add(u)

        except Exception as e:
            print(f"  ❌ Error: {e}")

    print(f"\n🔍 Total found: {len(all_found_urls)} URLs")

    # Filter valid image URLs
    valid_urls = []
    for url in all_found_urls:
        if len(url) > 2000:
            continue
        url_lower = url.lower()
        if any(ext in url_lower for ext in ['.png', '.jpg', '.jpeg', '.webp', '.gif']):
            valid_urls.append(url)
        elif any(keyword in url_lower for keyword in ['image', 'img', 'photo', 'screenshot', 'cdn']):
            valid_urls.append(url)

    print(f"📥 Valid image URLs: {len(valid_urls)}")

    # Download
    downloaded_files = []
    downloaded_count = 0

    for i, url in enumerate(valid_urls[:100], 1):  # Limit 100
        success, filename = download_image(url, DOWNLOAD_DIR, i)
        if success and filename:
            downloaded_files.append(filename)
            downloaded_count += 1
        time.sleep(0.2)

    # Copy to website/images folder
    print(f"\n📋 Copying to website/images/...")
    import shutil
    copied_count = 0
    for file in DOWNLOAD_DIR.iterdir():
        if file.is_file():
            dest = IMAGES_DIR / file.name
            if not dest.exists():
                shutil.copy2(file, dest)
                copied_count += 1

    print("\n" + "=" * 60)
    print(f"✅ Done!")
    print(f"   Downloaded: {downloaded_count} images")
    print(f"   Copied to website/images: {copied_count} new images")
    print(f"\n📂 Downloaded images at:")
    print(f"   {DOWNLOAD_DIR}")
    print(f"\n📂 Website images at:")
    print(f"   {IMAGES_DIR}")

    # Show what's in website/images
    print(f"\n🖼️  Current images in website/images:")
    image_files = sorted([f for f in IMAGES_DIR.iterdir() if f.is_file()])
    for i, file in enumerate(image_files[-20:], 1):  # Last 20
        size_mb = file.stat().st_size / (1024 * 1024)
        print(f"   [{i}] {file.name} ({size_mb:.2f} MB)")

    print("\n💡 Next step:")
    print("   Add new images to website/script.js galleryItems array!")
    print("=" * 60)

if __name__ == "__main__":
    scrape_and_download()
